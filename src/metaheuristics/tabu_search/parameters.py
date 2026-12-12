"""Parâmetros da Busca Tabu.

``ParametrosTS`` tem os campos que toda Busca Tabu usa (lista tabu, parada e vizinhança) e os dois path relinkings
opcionais (``None`` desliga): ``relink`` e ``path_relinking`` (``src/heuristics/relinking/parameters.py``). Uma
variante (``src/experiments/variants/``) declara a configuração completa ou deriva a do seu baseline com
``dataclasses.replace``.

Referência dos valores usados nos testes: a v2 do notebook do Renan usa lista tabu de tamanho 8,
300 iterações e 50 sem melhora. Nos experimentos, a parada é só por tempo (``max_iter`` e
``max_iter_sem_melhoria`` iguais a ``None``).
"""

from dataclasses import dataclass

from src.heuristics.relinking.parameters import PathRelinking, RelinkAberturas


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
        relink: path relinking periódico no vetor de abertura (``None`` = desligado).
        path_relinking: path relinking nas alocações depois do prazo ``J`` (até ``J/10`` segundos a mais; ``None`` =
            desligado). Os path relinkings periódicos (``periodicos``) são só do PSO.

    """

    tamanho_lista_tabu: int | None
    divisor_lista_tabu: int | None
    max_iter: int | None
    max_iter_sem_melhoria: int | None
    vizinhanca_n22: bool
    troca_flexivel: bool
    relink: RelinkAberturas | None = None
    path_relinking: PathRelinking | None = None

    def __post_init__(self) -> None:
        """Recusa combinações inválidas.

        Raises:
            ValueError: se não for informado exatamente um entre ``tamanho_lista_tabu`` e ``divisor_lista_tabu``, se
                ``vizinhanca_n22`` e ``troca_flexivel`` forem usadas juntas ou se houver path relinking periódico.

        """
        if (self.tamanho_lista_tabu is None) == (self.divisor_lista_tabu is None):
            raise ValueError("informe exatamente um entre tamanho_lista_tabu e divisor_lista_tabu")
        if self.vizinhanca_n22 and self.troca_flexivel:
            raise ValueError("vizinhanca_n22 e troca_flexivel não podem ser usadas juntas")
        if self.path_relinking is not None and self.path_relinking.periodicos:
            raise ValueError("a Busca Tabu não tem path relinking periódico (periodicos deve ser 0)")

    def tamanho_para(self, n_facilidades: int, n_clientes: int) -> int:
        """Tamanho da lista tabu numa instância.

        Args:
            n_facilidades: número de facilidades (J).
            n_clientes: número de clientes (C).

        Returns:
            O tamanho fixo, ou ``(J + C) / divisor`` arredondado para o inteiro mais próximo (no mínimo 1).

        """
        if self.tamanho_lista_tabu is not None:
            return self.tamanho_lista_tabu
        assert self.divisor_lista_tabu is not None  # garantido por __post_init__
        return max(1, int((n_facilidades + n_clientes) / self.divisor_lista_tabu + 0.5))
