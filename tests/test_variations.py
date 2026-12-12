"""Peças novas das variantes: inércia, coeficientes, construtiva por demanda, elite e relink, fechamento, N2_2."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.heuristics.constructive import aleatoria, demanda, gulosa
from src.heuristics.decoder.representation import Representacao
from src.heuristics.local_search.first_improvement import busca_local
from src.heuristics.neighborhoods.neighborhood import aplicar_movimento, avaliar_vizinhanca
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.relinking.opening_space import EliteDeAberturas, pontos_do_caminho
from src.metaheuristics.pso.dynamics import coeficientes, inercia
from src.metaheuristics.pso.parameters import ParametrosPSO
from src.metaheuristics.tabu_search.parameters import ParametrosTS
from src.utils.instance_reader import carregar_instancia


def _p(**mudancas) -> ParametrosPSO:
    base = dict(
        n_particulas=30, max_iter=None, max_sem_melhoria=None, w_inicial=0.9, w_final=0.4, forma_inercia="lin",
        c1=2.0, c1_final=2.0, c2=2.0, c2_final=2.0, vmax=4.0, xlim=10.0, usar_prioridade=True, ordem_fixa="demanda",
        abertura_por_velocidade=False, busca_local=True, fechamento_na_busca_local=False, passadas_busca_local=5,
        reinicio_limite=None, reinicio_fracao=0.4, relink_periodo=None, relink_elites=5, relink_pontos=10,
    )
    base.update(mudancas)
    return ParametrosPSO(**base)


# --- inércia e coeficientes -------------------------------------------------------------------------------------


@pytest.mark.parametrize("forma", ["lin", "exp", "quad"])
def test_inercia_comeca_em_wi_e_termina_em_wf(forma: str) -> None:
    p = _p(forma_inercia=forma)
    assert inercia(p, 0.0) == pytest.approx(0.9) and inercia(p, 1.0) == pytest.approx(0.4)


def test_inercia_exp_cai_antes_e_quad_cai_depois_da_linear() -> None:
    meio = {f: inercia(_p(forma_inercia=f), 0.5) for f in ("lin", "exp", "quad")}
    assert meio["exp"] < meio["lin"] < meio["quad"]


def test_inercia_adaptativa_vai_de_wmin_a_wmax_com_a_taxa_de_sucesso() -> None:
    p = _p(forma_inercia="adapt", w_inicial=1.0, w_final=0.0)
    assert inercia(p, 0.3, taxa_sucesso=0.0) == pytest.approx(0.0)
    assert inercia(p, 0.3, taxa_sucesso=1.0) == pytest.approx(1.0)
    assert inercia(p, 0.9, taxa_sucesso=0.25) == pytest.approx(0.25)  # não depende do tempo


def test_forma_de_inercia_desconhecida() -> None:
    with pytest.raises(ValueError, match="desconhecida"):
        inercia(_p(forma_inercia="xyz"), 0.5)


def test_coeficientes_variam_linearmente() -> None:
    p = _p(c1=1.5, c1_final=1.2, c2=1.5, c2_final=1.8)
    assert coeficientes(p, 0.0) == (1.5, 1.5)
    assert coeficientes(p, 1.0) == pytest.approx((1.2, 1.8))
    assert coeficientes(p, 0.5) == pytest.approx((1.35, 1.65))


# --- construtiva por demanda e ordem fixa por custo ----------------------------------------------------------------


@pytest.mark.parametrize("nome", ["toy", "I_50", "I_300"])
def test_construtiva_demanda_e_viavel_e_deterministica(nome: str) -> None:
    inst = carregar_instancia(nome)
    a, b = demanda(inst, 0), demanda(inst, 99)
    assert eh_viavel(a, inst) and avaliacao(a, inst) == avaliacao(b, inst)


def test_demanda_atende_o_maior_cliente_na_primeira_facilidade_aberta(toy: Instance) -> None:
    sol = demanda(toy, 0)
    maior = int(np.argmax(toy.demandas))
    primeira = int(np.argsort(toy.razao_custo_capacidade, kind="stable")[0])
    assert sol.X[maior, primeira] > 0


def test_ordem_fixa_por_custo_ordena_pelo_menor_custo(toy: Instance) -> None:
    ordem = Representacao(toy, usar_prioridade=False, ordem_fixa="custo").ordem_clientes(np.zeros(toy.J))
    custos = toy.custos_transporte.min(axis=1)[ordem]
    assert (np.diff(custos) >= 0).all()
    with pytest.raises(ValueError, match="desconhecida"):
        Representacao(toy, usar_prioridade=False, ordem_fixa="xyz")


# --- elite e path relinking -----------------------------------------------------------------------------------------


def test_arquivo_elite_guarda_as_melhores_distintas_e_viaveis() -> None:
    arq = EliteDeAberturas(2)
    a, b, c = np.array([1, 0, 1]), np.array([1, 1, 0]), np.array([0, 1, 1])
    assert arq.oferecer((0, 50), a) and arq.oferecer((0, 40), b)
    assert not arq.oferecer((0, 40), b)          # repetida
    assert not arq.oferecer((1, 10), c)          # inviável
    assert not arq.oferecer((0, 60), c)          # pior que a pior guardada (cheio)
    assert arq.oferecer((0, 30), c)              # entra e expulsa a pior
    assert [apt for apt, _ in arq.itens] == [(0, 30), (0, 40)]
    assert arq.melhor() is not None and arq.melhor()[0] == (0, 30)
    assert arq.sortear_origem(np.random.default_rng(0)) is not None
    assert EliteDeAberturas(3).sortear_origem(np.random.default_rng(0)) is None


def test_pontos_do_caminho_ficam_entre_origem_e_guia() -> None:
    origem = np.zeros(10, dtype=bool)
    guia = np.ones(10, dtype=bool)
    pontos = pontos_do_caminho(origem, guia, np.random.default_rng(0), 4)
    assert 1 <= len(pontos) <= 4
    quantidades = [int(p.sum()) for p in pontos]
    assert quantidades == sorted(set(quantidades)) and 0 < quantidades[0] and quantidades[-1] < 10
    assert pontos_do_caminho(origem, origem, np.random.default_rng(0), 4) == []


# --- fechamento de facilidade na busca local --------------------------------------------------------------------------


@pytest.mark.parametrize("nome", ["toy", "I_50"])
@pytest.mark.parametrize("semente", [0, 1, 2])
def test_busca_local_com_fechamento_continua_viavel_e_nao_piora(nome: str, semente: int) -> None:
    inst = carregar_instancia(nome)
    partida = aleatoria(inst, semente)
    resultado = busca_local(partida, inst, fechamento=True)
    assert eh_viavel(resultado, inst)
    assert avaliacao(resultado, inst) <= avaliacao(partida, inst)
    assert int(resultado.y.sum()) <= int(busca_local(partida, inst).y.sum()) + 2  # tende a abrir menos


def test_fechamento_reduz_facilidades_abertas_na_i50() -> None:
    inst = carregar_instancia("I_50")
    partida = aleatoria(inst, 0)
    sem = busca_local(partida, inst)
    com = busca_local(partida, inst, fechamento=True)
    assert int(com.y.sum()) < int(sem.y.sum())


# --- N2_2 (troca parcial) na vizinhança da Busca Tabu ---------------------------------------------


@pytest.mark.parametrize("nome", ["toy", "I_50"])
def test_n22_deltas_e_viabilidade(nome: str) -> None:
    inst = carregar_instancia(nome)
    rng = np.random.default_rng(0)
    for partida in (gulosa(inst, 0), aleatoria(inst, 3)):
        estado = EstadoBusca(inst, partida)
        viz = avaliar_vizinhanca(estado, incluir_n22=True)
        assert len(viz.n22) > 0
        assert len(viz) == len(viz.n1) + len(viz.n2) + len(viz.n22)
        for k in rng.choice(np.arange(len(viz.n1) + len(viz.n2), len(viz)), size=min(15, len(viz.n22)), replace=False):
            k = int(k)
            mov = viz.movimento(k)
            assert len(mov) == 5 and mov[4] > 0
            novo = EstadoBusca(inst, partida)
            aplicar_movimento(novo, mov, int(viz.delta[k]))
            assert eh_viavel(novo.solucao, inst)
            assert novo.custo == avaliacao(novo.solucao, inst)


def test_n22_so_aparece_quando_pedido_e_nao_duplica_o_n2(toy: Instance) -> None:
    estado = EstadoBusca(toy, gulosa(toy, 0))
    assert len(avaliar_vizinhanca(estado).n22) == 0
    viz = avaliar_vizinhanca(estado, incluir_n22=True)
    assert (viz.n22[:, 4] > 0).all()
    for c1, c2, f1, f2, q in viz.n22:
        assert estado.solucao.X[c1, f1] != estado.solucao.X[c2, f2]
        assert q == min(estado.solucao.X[c1, f1], estado.solucao.X[c2, f2])


# --- troca única, total ou parcial (n2flex) -------------------------------------------------------------------


def _chaves(movimentos: np.ndarray) -> set[tuple[int, int, int, int]]:
    return {(int(m[0]), int(m[1]), int(m[2]), int(m[3])) for m in movimentos}


@pytest.mark.parametrize("nome", ["toy", "I_50"])
def test_troca_flexivel_e_a_melhor_das_duas_por_par(nome: str) -> None:
    inst = carregar_instancia(nome)
    for partida in (gulosa(inst, 0), aleatoria(inst, 3), aleatoria(inst, 4)):
        estado = EstadoBusca(inst, partida)
        separadas = avaliar_vizinhanca(estado, incluir_n22=True)
        flex = avaliar_vizinhanca(estado, troca_flexivel=True)
        assert len(flex.n1) == len(separadas.n1)
        deltas_n2 = separadas.delta[len(separadas.n1): len(separadas.n1) + len(separadas.n2)]
        total = {tuple(int(x) for x in m): int(d) for m, d in zip(separadas.n2, deltas_n2, strict=True)}
        parcial = {
            tuple(int(x) for x in m[:4]): int(d)
            for m, d in zip(separadas.n22, separadas.delta[len(separadas.n1) + len(separadas.n2):], strict=True)
        }
        pares = set(total) | set(parcial)
        # um movimento por par, nenhum par repetido entre a total e a parcial
        assert _chaves(flex.n2).isdisjoint(_chaves(flex.n22))
        assert _chaves(flex.n2) | _chaves(flex.n22) == pares
        assert len(flex.n2) + len(flex.n22) == len(pares)
        # e o escolhido é o de menor delta (a total no empate)
        delta_n2 = flex.delta[len(flex.n1): len(flex.n1) + len(flex.n2)]
        delta_n22 = flex.delta[len(flex.n1) + len(flex.n2):]
        for m, d in zip(flex.n2, delta_n2, strict=True):
            chave = tuple(int(x) for x in m)
            assert d == total[chave] and d <= parcial.get(chave, d)
        for m, d in zip(flex.n22, delta_n22, strict=True):
            chave = tuple(int(x) for x in m[:4])
            assert d == parcial[chave] and (chave not in total or d < total[chave])


@pytest.mark.parametrize("nome", ["toy", "I_50"])
def test_troca_flexivel_gera_movimentos_viaveis(nome: str) -> None:
    inst = carregar_instancia(nome)
    rng = np.random.default_rng(0)
    for partida in (gulosa(inst, 0), aleatoria(inst, 5)):
        estado = EstadoBusca(inst, partida)
        viz = avaliar_vizinhanca(estado, troca_flexivel=True)
        inicio = len(viz.n1)
        for k in rng.choice(np.arange(inicio, len(viz)), size=min(40, len(viz) - inicio), replace=False):
            novo = EstadoBusca(inst, partida)
            aplicar_movimento(novo, viz.movimento(int(k)), int(viz.delta[k]))
            assert eh_viavel(novo.solucao, inst) and novo.custo == avaliacao(novo.solucao, inst)


def test_troca_flexivel_nao_pode_ser_usada_com_n22(toy: Instance) -> None:
    from dataclasses import replace

    from src.metaheuristics.tabu_search.algorithm import busca_tabu

    p = ParametrosTS(
        tamanho_lista_tabu=8, divisor_lista_tabu=None, max_iter=10, max_iter_sem_melhoria=5, vizinhanca_n22=True,
        troca_flexivel=True,
        relink_periodo=None, relink_elites=5, relink_pontos=10,
    )
    with pytest.raises(ValueError, match="juntas"):
        busca_tabu(toy, p, gulosa, 0)
    assert replace(p, vizinhanca_n22=False).troca_flexivel


# --- gulosa com desempate aleatório (T) -----------------------------------------------------------------------------


def test_gulosa_desempate_e_viavel_reprodutivel_e_diversa() -> None:
    from src.heuristics.constructive import gulosa_desempate

    inst = carregar_instancia("I_50")
    custos = [avaliacao(gulosa_desempate(inst, s), inst) for s in range(6)]
    assert all(eh_viavel(gulosa_desempate(inst, s), inst) for s in range(3))
    assert custos[2] == avaliacao(gulosa_desempate(inst, 2), inst)           # mesma semente, mesma solução
    assert len(set(custos)) > 1                                              # sementes diferentes, soluções diferentes
    base = avaliacao(gulosa(inst, 0), inst)
    assert all(abs(c - base) / base < 0.05 for c in custos)                  # qualidade da mesma ordem da gulosa


def test_gulosa_desempate_sem_empates_relevantes_igual_a_gulosa(toy: Instance) -> None:
    from src.heuristics.constructive import gulosa_desempate

    assert avaliacao(gulosa_desempate(toy, 7), toy) == avaliacao(gulosa(toy, 0), toy)


def test_tamanho_da_lista_tabu_proporcional_a_instancia() -> None:
    base = ParametrosTS(
        tamanho_lista_tabu=None, divisor_lista_tabu=20, max_iter=1, max_iter_sem_melhoria=None, vizinhanca_n22=False,
        troca_flexivel=False, relink_periodo=None, relink_elites=5, relink_pontos=10,
    )
    assert [base.tamanho_para(j, c) for j, c in [(50, 115), (100, 253), (300, 705), (1000, 2305)]] == [8, 18, 50, 165]
    with pytest.raises(ValueError, match="exatamente um"):
        replace(base, tamanho_lista_tabu=8).tamanho_para(50, 115)
