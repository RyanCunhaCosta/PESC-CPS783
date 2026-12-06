"""Parâmetros da Busca Tabu.

Sem valores padrão: cada experimento (``experiments/variants/``) declara todos os campos, para que a
configuração completa fique visível no próprio arquivo.

Referência dos valores usados nos testes: a v2 do notebook do Renan usa lista tabu de tamanho 8,
300 iterações e 50 sem melhora. Nos experimentos, a parada é só por tempo (``max_iter`` e
``max_iter_sem_melhoria`` iguais a ``None``).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ParametrosTS:
    """Configuração de uma Busca Tabu.

    Attributes:
        tamanho_lista_tabu: por quantas iterações um movimento fica proibido.
        max_iter: limite de iterações (``None`` = sem limite).
        max_iter_sem_melhoria: para após tantas iterações sem melhorar o melhor custo
            (``None`` = sem limite).
        vizinhanca_n22: se ``True``, a vizinhança inclui a troca parcial (N2_2, ``partial_swap.py``) além de N1 e N2,
            como movimentos separados.
        troca_flexivel: se ``True``, a troca é única, total ou parcial: para cada par de clientes e facilidades vale só
            a melhor entre a troca total (N2) e a parcial (N2_2). Não pode ser usado junto com ``vizinhanca_n22``.
        relink_periodo: a cada tantas iterações, faz path relinking entre soluções elite (``None`` = desligado).
        relink_elites: tamanho do conjunto de soluções elite.
        relink_pontos: máximo de soluções intermediárias avaliadas em cada caminho.

    """

    tamanho_lista_tabu: int
    max_iter: int | None
    max_iter_sem_melhoria: int | None
    vizinhanca_n22: bool
    troca_flexivel: bool
    relink_periodo: int | None
    relink_elites: int
    relink_pontos: int
