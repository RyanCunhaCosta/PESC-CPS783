"""Vizinhanças (N1, N2, N2_2 e troca flexível): núcleo numba, NumPy e deltas."""

from __future__ import annotations

import numpy as np
import pytest
from references import renan as ref

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.heuristics.constructive import Construtiva, aleatoria, demanda, gulosa, gulosa_desempate
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.constructive.randomized import solucao_aleatoria_viavel
from src.heuristics.neighborhoods.neighborhood import aplicar_movimento, avaliar_vizinhanca
from src.heuristics.neighborhoods.state import EstadoBusca


def test_n22_deltas_e_viabilidade(instancia: Instance) -> None:
    inst = instancia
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


def _chaves(movimentos: np.ndarray) -> set[tuple[int, int, int, int]]:
    return {(int(m[0]), int(m[1]), int(m[2]), int(m[3])) for m in movimentos}


def test_troca_flexivel_e_a_melhor_das_duas_por_par(instancia: Instance) -> None:
    inst = instancia
    for partida in (gulosa(inst, 0), aleatoria(inst, 3), aleatoria(inst, 4)):
        estado = EstadoBusca(inst, partida)
        separadas = avaliar_vizinhanca(estado, incluir_n22=True)
        flex = avaliar_vizinhanca(estado, troca_flexivel=True)
        assert len(flex.n1) == len(separadas.n1)
        deltas_n2 = separadas.delta[len(separadas.n1) : len(separadas.n1) + len(separadas.n2)]
        total = {tuple(int(x) for x in m): int(d) for m, d in zip(separadas.n2, deltas_n2, strict=True)}
        parcial = {
            tuple(int(x) for x in m[:4]): int(d)
            for m, d in zip(separadas.n22, separadas.delta[len(separadas.n1) + len(separadas.n2) :], strict=True)
        }
        pares = set(total) | set(parcial)
        # um movimento por par, nenhum par repetido entre a total e a parcial
        assert _chaves(flex.n2).isdisjoint(_chaves(flex.n22))
        assert _chaves(flex.n2) | _chaves(flex.n22) == pares
        assert len(flex.n2) + len(flex.n22) == len(pares)
        # e o escolhido é o de menor delta (a total no empate)
        delta_n2 = flex.delta[len(flex.n1) : len(flex.n1) + len(flex.n2)]
        delta_n22 = flex.delta[len(flex.n1) + len(flex.n2) :]
        for m, d in zip(flex.n2, delta_n2, strict=True):
            chave = tuple(int(x) for x in m)
            assert d == total[chave] and d <= parcial.get(chave, d)
        for m, d in zip(flex.n22, delta_n22, strict=True):
            chave = tuple(int(x) for x in m[:4])
            assert d == parcial[chave] and (chave not in total or d < total[chave])


def test_troca_flexivel_gera_movimentos_viaveis(instancia: Instance) -> None:
    inst = instancia
    rng = np.random.default_rng(0)
    for partida in (gulosa(inst, 0), aleatoria(inst, 5)):
        estado = EstadoBusca(inst, partida)
        viz = avaliar_vizinhanca(estado, troca_flexivel=True)
        inicio = len(viz.n1)
        for k in rng.choice(np.arange(inicio, len(viz)), size=min(40, len(viz) - inicio), replace=False):
            novo = EstadoBusca(inst, partida)
            aplicar_movimento(novo, viz.movimento(int(k)), int(viz.delta[k]))
            assert eh_viavel(novo.solucao, inst) and novo.custo == avaliacao(novo.solucao, inst)


def test_mesmos_vizinhos_custos_e_ordem(instancia: Instance) -> None:
    inst = instancia
    rng = np.random.default_rng(1)
    partidas = [solucao_gulosa(inst)] + [solucao_aleatoria_viavel(inst, rng) for _ in range(3)]
    for partida in partidas:
        estado = EstadoBusca(inst, partida)
        for _ in range(10):  # passeio aleatório pela vizinhança
            viz = avaliar_vizinhanca(estado)
            y, X = estado.solucao.como_listas()
            esperado = ref.vizinhos_avaliados([y, X], inst, estado.custo)
            obtido = [(estado.custo + int(viz.delta[k]), viz.movimento(k)) for k in range(len(viz))]
            assert obtido == esperado

            k = int(rng.integers(len(viz)))
            movimento = viz.movimento(k)
            vizinho = ref.aplicar_movimento([y, X], movimento, inst)
            aplicar_movimento(estado, movimento, int(viz.delta[k]))
            assert list(estado.solucao.como_listas()) == vizinho
            assert estado.custo == avaliacao(estado.solucao, inst)
            assert np.array_equal(estado.carga, estado.solucao.cargas())
            bloqueio = inst.matriz_conflitos.astype(int) @ (estado.solucao.X > 0).astype(int)
            assert np.array_equal(estado.bloqueio, bloqueio)
            assert eh_viavel(estado.solucao, inst)


@pytest.mark.parametrize("construtiva", [gulosa, gulosa_desempate, demanda, aleatoria])
def test_aberta_se_e_somente_se_tem_carga(instancia: Instance, construtiva: Construtiva) -> None:
    """A coerência de que dependem os deltas de N1: o núcleo numba não confere ``y[f1]`` ao fechar ``f1``."""
    sol = construtiva(instancia, 0)
    assert np.array_equal(sol.y == 1, sol.X.sum(axis=0) > 0)
