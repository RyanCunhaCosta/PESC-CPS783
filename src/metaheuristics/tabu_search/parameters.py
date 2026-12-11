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
        tamanho_lista_tabu: por quantas iterações um movimento fica proibido (``None`` quando o tamanho vem de
            ``divisor_lista_tabu``).
        divisor_lista_tabu: se informado, o tamanho da lista é proporcional à instância, ``(J + C) / divisor``
            arredondado (J facilidades, C clientes), fixo durante a execução.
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
        path_relinking: se ``True``, depois do prazo ``J`` da metaheurística roda o path relinking sobre a lista
            elite (até ``J/10`` segundos a mais; ver ``src/heuristics/path_relinking``).
        pr_elite: capacidade da lista elite do path relinking (padrão 20, o valor do documento do grupo).
        pr_guia: guia do path relinking: ``"distante"`` (a mais distante da inicial, como no documento) ou
            ``"aleatoria"`` (sorteada entre as outras da elite; controle da escolha da guia).

    """

    tamanho_lista_tabu: int | None
    divisor_lista_tabu: int | None
    max_iter: int | None
    max_iter_sem_melhoria: int | None
    vizinhanca_n22: bool
    troca_flexivel: bool
    relink_periodo: int | None
    relink_elites: int
    relink_pontos: int
    path_relinking: bool = False
    pr_elite: int = 20
    pr_guia: str = "distante"

    def tamanho_para(self, n_facilidades: int, n_clientes: int) -> int:
        """Tamanho da lista tabu numa instância.

        Args:
            n_facilidades: número de facilidades (J).
            n_clientes: número de clientes (C).

        Returns:
            O tamanho fixo, ou ``(J + C) / divisor`` arredondado para o inteiro mais próximo (no mínimo 1).

        Raises:
            ValueError: se não for informado exatamente um entre ``tamanho_lista_tabu`` e ``divisor_lista_tabu``.

        """
        if (self.tamanho_lista_tabu is None) == (self.divisor_lista_tabu is None):
            raise ValueError("informe exatamente um entre tamanho_lista_tabu e divisor_lista_tabu")
        if self.tamanho_lista_tabu is not None:
            return self.tamanho_lista_tabu
        assert self.divisor_lista_tabu is not None
        return max(1, int((n_facilidades + n_clientes) / self.divisor_lista_tabu + 0.5))
