"""Estrutura dos arquivos de ``src/experiments/variants/``: molde, nomes e coerência com a taxonomia."""

from __future__ import annotations

import re
from types import ModuleType

import pytest

from src.experiments.catalog import (
    EXPERIMENTOS,
    METAHEURISTICAS,
    PLANEJADOS,
    TODOS,
    carregar_experimentos,
    executar_metaheuristica,
)
from src.heuristics.constructive import aleatoria, demanda, gulosa, gulosa_desempate
from src.metaheuristics.pso.parameters import ParametrosPSO
from src.metaheuristics.tabu_search.parameters import ParametrosTS
from src.utils.paths import RAIZ

CONSTRUTIVAS = {"G": gulosa, "T": gulosa_desempate, "D": demanda, "R": aleatoria}
CONSTRUTIVAS_DA_TAXONOMIA = {"G", "T", "D", "R"}
ESTRUTURAS_PSO = {"Y": (False, False), "YP": (True, False), "YPL": (True, True)}
INERCIAS = {"w_9to4_lin", "w_9to4_exp", "w_9to4_quad", "w_7_const", "w_adapt"}
EXTRAS = {"bin_vel", "coef_lin", "close", "n22", "n2flex", "p50", "p100", "pr", "pr_e5", "pr_e50", "pr_mix", "pr_per", "pr_pso", "pr_rand", "t110", "ord_cost", "restart", "relink", "tabu_jc20"}
LINHAS_OBRIGATORIAS = ("Hipótese:", "Baseline:", "Diferença:", "Autor:")
SECOES_OBRIGATORIAS = ("Nocional", "Objetivo", "Referências")
SECOES_DO_ESQUELETO = ("Configuração prevista", "Pendente")


def _campos(nome: str) -> dict[str, object]:
    """Decompõe um nome canônico nos campos da taxonomia."""
    partes = nome.split("-")
    construtiva, algoritmo = partes[0], partes[1]
    if algoritmo == "PSO":
        return {
            "construtiva": construtiva,
            "algoritmo": algoritmo,
            "estrutura": partes[2],
            "inercia": partes[3],
            "extras": partes[4:],
        }
    return {"construtiva": construtiva, "algoritmo": algoritmo, "extras": partes[2:]}


def _arquivo(modulo: ModuleType) -> str:
    return modulo.__name__.split(".")[-1]


def _linha(modulo: ModuleType, prefixo: str) -> str:
    """Valor de uma linha ``Chave: valor`` do docstring."""
    doc = modulo.__doc__ or ""
    return next(linha.split(":", 1)[1].strip() for linha in doc.splitlines() if linha.startswith(prefixo))


# ---------------------------------------------------------------------------
# Todos os arquivos (implementados e planejados)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("nome", list(TODOS))
def test_arquivo_bate_com_o_nome(nome: str) -> None:
    assert _arquivo(TODOS[nome]) == nome.lower().replace("-", "_")


@pytest.mark.parametrize("nome", list(TODOS))
def test_nome_segue_a_taxonomia(nome: str) -> None:
    campos = _campos(nome)
    assert campos["construtiva"] in CONSTRUTIVAS_DA_TAXONOMIA
    assert campos["algoritmo"] in ("TS", "PSO")
    extras = campos["extras"]
    assert extras == sorted(extras), "os extras devem estar em ordem alfabética"
    assert set(extras) <= EXTRAS, f"extra desconhecido: {set(extras) - EXTRAS}"
    assert re.fullmatch(r"[A-Za-z0-9_-]+", nome), "o nome vira nome de pasta: só letras, números, _ e -"
    if campos["algoritmo"] == "PSO":
        assert campos["estrutura"] in ESTRUTURAS_PSO
        assert campos["inercia"] in INERCIAS


@pytest.mark.parametrize("nome", list(TODOS))
def test_docstring_documenta_o_experimento(nome: str) -> None:
    doc = TODOS[nome].__doc__ or ""
    linhas = [linha.strip() for linha in doc.splitlines()]
    for prefixo in LINHAS_OBRIGATORIAS:
        assert any(linha.startswith(prefixo) for linha in linhas), f"{nome}: falta a linha '{prefixo}'"
    for secao in SECOES_OBRIGATORIAS:
        assert secao in linhas, f"{nome}: falta a seção '{secao}'"


@pytest.mark.parametrize("nome", list(TODOS))
def test_baseline_existe(nome: str) -> None:
    baseline = _linha(TODOS[nome], "Baseline:")
    assert baseline == "n/a" or baseline in TODOS, f"{nome}: baseline '{baseline}' não é um experimento"
    assert baseline != nome


@pytest.mark.parametrize("nome", list(TODOS))
def test_hipotese_existe_em_docs(nome: str) -> None:
    hipotese = _linha(TODOS[nome], "Hipótese:")
    if hipotese.startswith("nenhuma"):
        return
    codigo = hipotese.split()[0]
    assert re.fullmatch(r"H\d+", codigo), f"{nome}: hipótese '{hipotese}' fora do formato H#"
    texto = (RAIZ / "experiments" / "hypotheses.md").read_text(encoding="utf-8")
    assert f"| {codigo} |" in texto, f"{nome}: {codigo} não está em experiments/hypotheses.md"


def test_nomes_unicos_e_ordenados() -> None:
    assert len(set(TODOS)) == len(TODOS)
    assert list(TODOS) == sorted(TODOS, key=str.lower)
    assert list(carregar_experimentos()) == list(TODOS)


def test_modelo_nao_e_carregado() -> None:
    assert all(not _arquivo(modulo).startswith("_") for modulo in TODOS.values())


def test_implementados_e_planejados_particionam_o_catalogo() -> None:
    assert set(EXPERIMENTOS) | set(PLANEJADOS) == set(TODOS)
    assert not set(EXPERIMENTOS) & set(PLANEJADOS)
    assert METAHEURISTICAS == list(EXPERIMENTOS)


# ---------------------------------------------------------------------------
# Variantes implementadas
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("nome", METAHEURISTICAS)
def test_modulo_tem_o_molde(nome: str) -> None:
    modulo = EXPERIMENTOS[nome]
    for atributo in ("NOME", "CONSTRUTIVA", "PARAMETROS"):
        assert hasattr(modulo, atributo), f"{_arquivo(modulo)}.py não define {atributo}"
    assert callable(modulo.CONSTRUTIVA)
    # executar próprio só nas variantes com protocolo próprio (as demais usam o executar padrão do catálogo)
    assert hasattr(modulo, "executar") == hasattr(modulo, "PROTOCOLO"), _arquivo(modulo)
    assert getattr(modulo, "IMPLEMENTADO", True) is True


@pytest.mark.parametrize("nome", METAHEURISTICAS)
def test_parametros_derivam_do_baseline_declarado(nome: str) -> None:
    modulo = EXPERIMENTOS[nome]
    baseline = _linha(modulo, "Baseline:")
    if hasattr(modulo, "baseline"):
        assert modulo.baseline.NOME == baseline, f"{_arquivo(modulo)}.py importa o baseline errado"
    else:  # só as raízes da árvore (ou um baseline de outro algoritmo) declaram a configuração inteira
        assert baseline == "n/a" or type(EXPERIMENTOS[baseline].PARAMETROS) is not type(modulo.PARAMETROS)


@pytest.mark.parametrize("nome", METAHEURISTICAS)
def test_construtiva_e_parametros_batem_com_o_nome(nome: str) -> None:
    modulo, campos = EXPERIMENTOS[nome], _campos(nome)
    assert modulo.CONSTRUTIVA is CONSTRUTIVAS[str(campos["construtiva"])]
    extras = set(campos["extras"])
    tem_pr = any(e == "pr" or e.startswith("pr_") for e in extras)
    if campos["algoritmo"] == "TS":
        p = modulo.PARAMETROS
        assert isinstance(p, ParametrosTS)
        assert p.vizinhanca_n22 == ("n22" in extras)
        assert p.troca_flexivel == ("n2flex" in extras)
        assert (p.relink is not None) == ("relink" in extras)
        assert p.divisor_lista_tabu == (20 if "tabu_jc20" in extras else None)
        assert p.tamanho_lista_tabu == (None if "tabu_jc20" in extras else 8)
        assert (p.path_relinking is not None) == tem_pr
        return
    p = modulo.PARAMETROS
    assert isinstance(p, ParametrosPSO)
    d, cod = p.dinamica, p.codificacao
    prioridade, busca_local = ESTRUTURAS_PSO[str(campos["estrutura"])]
    assert (cod.usar_prioridade, p.busca_local is not None) == (prioridade, busca_local)
    inercia = str(campos["inercia"])
    if inercia.startswith("w_9to4_"):
        assert (d.w_inicial, d.w_final) == (0.9, 0.4) and d.forma_inercia == inercia.removeprefix("w_9to4_")
    elif inercia == "w_7_const":
        assert (d.w_inicial, d.w_final) == (0.7, 0.7) and d.forma_inercia == "lin"
    elif inercia == "w_adapt":
        assert d.forma_inercia == "adapt"
    # cada extra do nome liga exatamente o campo correspondente (e os que não estão no nome ficam desligados)
    assert (d.c1_final != d.c1 or d.c2_final != d.c2) == ("coef_lin" in extras)
    assert (cod.ordem_fixa == "custo") == ("ord_cost" in extras)
    assert p.n_particulas == (50 if "p50" in extras else 100 if "p100" in extras else 30)
    assert (p.path_relinking is not None) == tem_pr
    if p.path_relinking is not None:
        assert p.path_relinking.elite == (5 if "pr_e5" in extras else 50 if "pr_e50" in extras else 20)
        assert p.path_relinking.guia == ("aleatoria" if "pr_rand" in extras else "distante")
        assert p.path_relinking.periodicos == (3 if "pr_per" in extras else 0)
    assert cod.abertura_por_velocidade == ("bin_vel" in extras)
    assert (p.busca_local is not None and p.busca_local.fechamento) == ("close" in extras)
    assert (p.reinicio is not None) == ("restart" in extras)
    assert (p.relink is not None) == ("relink" in extras)


@pytest.mark.parametrize("nome", METAHEURISTICAS)
def test_parada_so_por_tempo(nome: str) -> None:
    p = EXPERIMENTOS[nome].PARAMETROS
    limites = [p.max_iter, getattr(p, "max_sem_melhoria", None), getattr(p, "max_iter_sem_melhoria", None)]
    assert all(limite is None for limite in limites)


# ---------------------------------------------------------------------------
# Variantes planejadas (esqueletos)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("nome", PLANEJADOS)
def test_esqueleto_documenta_configuracao_e_pendencias(nome: str) -> None:
    doc = TODOS[nome].__doc__ or ""
    linhas = [linha.strip() for linha in doc.splitlines()]
    for secao in SECOES_DO_ESQUELETO:
        assert secao in linhas, f"{nome}: falta a seção '{secao}'"
    assert _linha(TODOS[nome], "Status:").startswith("planejada")


@pytest.mark.parametrize("nome", PLANEJADOS)
def test_esqueleto_nao_roda(nome: str) -> None:
    assert TODOS[nome].IMPLEMENTADO is False
    with pytest.raises(KeyError, match="planejada"):
        executar_metaheuristica(nome, None, 0, 1.0)  # type: ignore[arg-type]
