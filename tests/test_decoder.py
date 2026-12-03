"""Decodificador do PSO em numba contra a referência em NumPy puro."""

from __future__ import annotations

import numpy as np
import pytest
from referencia_decodificador import DecodificadorReferencia

from src.evaluation.solution.feasibility import verificar_viabilidade
from src.evaluation.solution.objective import avaliacao
from src.metaheuristics.pso.decoder import Decodificador
from src.metaheuristics.pso.representation import Representacao
from src.utils.instance_reader import carregar_instancia


@pytest.mark.parametrize("nome", ["toy", "I_50", "I_200"])
@pytest.mark.parametrize("usar_prioridade", [False, True])
def test_decodificador_numba_igual_a_referencia(nome: str, usar_prioridade: bool) -> None:
    inst = carregar_instancia(nome)
    rep = Representacao(inst, usar_prioridade)
    novo, ref = Decodificador(inst, rep), DecodificadorReferencia(inst, rep)
    gerador = np.random.default_rng(123)
    for semente in range(40):
        posicao = gerador.uniform(-4, 4, rep.dimensao)
        sol, apt = novo.decodificar(posicao, np.random.default_rng(semente))
        sol_ref, apt_ref = ref.decodificar(posicao, np.random.default_rng(semente))
        assert apt == apt_ref
        assert np.array_equal(sol.y, sol_ref.y) and np.array_equal(sol.X, sol_ref.X)
        assert apt[1] == avaliacao(sol, inst)
        if apt[0] == 0:
            assert not verificar_viabilidade(sol, inst)
