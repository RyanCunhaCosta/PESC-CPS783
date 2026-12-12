"""Busca local de primeira melhora, com e sem fechamento de facilidades."""

from __future__ import annotations

import pytest

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.heuristics.constructive import aleatoria
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.local_search.first_improvement import busca_local


@pytest.mark.parametrize("semente", [0, 1, 2])
def test_busca_local_com_fechamento_continua_viavel_e_nao_piora(instancia: Instance, semente: int) -> None:
    inst = instancia
    partida = aleatoria(inst, semente)
    resultado = busca_local(partida, inst, fechamento=True)
    assert eh_viavel(resultado, inst)
    assert avaliacao(resultado, inst) <= avaliacao(partida, inst)
    assert int(resultado.y.sum()) <= int(busca_local(partida, inst).y.sum()) + 2  # tende a abrir menos


def test_fechamento_reduz_facilidades_abertas_na_i50(i50: Instance) -> None:
    inst = i50
    partida = aleatoria(inst, 0)
    sem = busca_local(partida, inst)
    com = busca_local(partida, inst, fechamento=True)
    assert int(com.y.sum()) < int(sem.y.sum())


def test_busca_local_melhora_e_mantem_viavel(toy: Instance, i50: Instance) -> None:
    for inst in (toy, i50):
        partida = solucao_gulosa(inst)
        melhorada = busca_local(partida, inst)
        assert eh_viavel(melhorada, inst)
        assert avaliacao(melhorada, inst) <= avaliacao(partida, inst)
