"""Corte do tempo no visualizador de resultados."""

from __future__ import annotations

from src.evaluation.viewer.build import cortar


def test_cortar_usa_a_ultima_melhoria_ate_o_instante() -> None:
    melhorias = [[0, 0.0, 100], [5, 2.0, 90], [9, 5.5, 80], [20, 10.2, 70]]
    assert cortar(melhorias, 10.0) == [100, 90, 90, 90, 90, 80, 80, 80, 80, 70]


def test_cortar_antes_da_primeira_melhoria() -> None:
    assert cortar([[0, 3.0, 50]], 10.0) == [50] * 10
