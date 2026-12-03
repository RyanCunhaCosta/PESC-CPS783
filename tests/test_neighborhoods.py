"""A avaliação vetorizada de N1/N2 deve repetir exatamente a do notebook do Renan."""

from __future__ import annotations

import numpy as np
import pytest
import referencia_renan as ref

from src.domain.instance import Instance
from src.evaluation.solution.feasibility import eh_viavel
from src.evaluation.solution.objective import avaliacao
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.constructive.randomized import solucao_aleatoria_viavel
from src.heuristics.local_search.first_improvement import busca_local
from src.heuristics.neighborhoods.neighborhood import aplicar_movimento, avaliar_vizinhanca
from src.heuristics.neighborhoods.state import EstadoBusca
from src.utils.instance_reader import carregar_instancia


@pytest.mark.parametrize("nome", ["toy", "I_50"])
def test_mesmos_vizinhos_custos_e_ordem(nome: str) -> None:
    inst = carregar_instancia(nome)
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


def test_busca_local_melhora_e_mantem_viavel(toy: Instance, i50: Instance) -> None:
    for inst in (toy, i50):
        partida = solucao_gulosa(inst)
        melhorada = busca_local(partida, inst)
        assert eh_viavel(melhorada, inst)
        assert avaliacao(melhorada, inst) <= avaliacao(partida, inst)
