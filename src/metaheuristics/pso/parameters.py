"""Parâmetros do PSO e a origem dos valores de referência.

``ParametrosPSO`` tem os campos que todo PSO usa (tamanho do enxame, parada, ``Dinamica`` e ``Codificacao``) e os
recursos opcionais, em que ``None`` desliga o recurso: ``busca_local`` (PSO híbrido), ``reinicio``, ``relink`` e
``path_relinking``. Uma variante (``src/experiments/variants/``) declara a configuração completa ou deriva a do seu
baseline com ``dataclasses.replace``, mudando só o que a hipótese testa.

Valores de referência usados nas variantes:

- ``n_particulas = 30``: estudo de tamanho do enxame feito durante o desenvolvimento:
  de 10 a 100 partículas, as diferenças não foram estatisticamente significativas.
- ``c1 = c2 = 2,0``: Kennedy e Eberhart (1995); slide 14 do tema 10.
- ``vmax = 4,0``: slide 15 do tema 10 (mesmo valor do PSO binário).
- ``w_inicial = 0,9`` e ``w_final = 0,4``: inércia decrescente de Shi e Eberhart (1998); slide 16.
- ``xlim = 10,0``: limite da posição no PSO binário da mochila visto em aula.
- ``max_iter = 300`` e ``max_sem_melhoria = 50``: suficientes na toy (usados nos testes). Nos
  experimentos, a parada é só por tempo e esses dois limites ficam em ``None``.
- ``Reinicio(limite=100, fracao=0,4)``: o artigo de referência usa 10 iterações e 40%, mas ele roda só 10 iterações
  no total. Com parada por tempo, o PSO faz milhares de iterações e o gbest passa mais de 99% delas em sequências sem
  melhoria de 10 ou mais iterações (medido na I_50 e na I_300); 100 iterações deixam o reinício raro o bastante para
  o enxame convergir entre um reinício e outro.
"""

from dataclasses import dataclass
from typing import Literal, get_args

from src.heuristics.relinking.parameters import PathRelinking, RelinkAberturas

FormaInercia = Literal["lin", "exp", "quad", "adapt"]
"""Perfis de inércia: linear, exponencial, quadrática e adaptativa (ver ``dynamics.py``)."""

FORMAS_INERCIA: tuple[str, ...] = get_args(FormaInercia)

OrdemFixa = Literal["demanda", "custo"]
"""Ordem fixa de atendimento dos clientes no PSO sem prioridade (ver ``src/heuristics/decoder/representation.py``)."""

ORDENS_FIXAS: tuple[str, ...] = get_args(OrdemFixa)


@dataclass(frozen=True)
class Dinamica:
    """Equações de movimento: inércia, coeficientes de aceleração e limites.

    Attributes:
        w_inicial: inércia no início (valor alto favorece a diversificação). Na inércia adaptativa, é o limite
            superior (o maior entre ``w_inicial`` e ``w_final``) da faixa em que a inércia varia.
        w_final: inércia no fim (valor baixo favorece a intensificação). Na inércia adaptativa, é o limite inferior.
        forma_inercia: como a inércia vai de ``w_inicial`` a ``w_final``: ``"lin"`` (linear no tempo),
            ``"exp"`` (exponencial: cai rápido no início), ``"quad"`` (quadrática: cai devagar no início e rápido no
            fim) ou ``"adapt"`` (adaptativa, pela fração de partículas que melhoraram o pbest).
        c1: peso da experiência individual (pbest) no início.
        c1_final: peso da experiência individual no fim (varia linearmente no tempo; igual a ``c1`` = constante).
        c2: peso da experiência do enxame (gbest) no início.
        c2_final: peso da experiência do enxame no fim (igual a ``c2`` = constante).
        vmax: limite do módulo de cada componente da velocidade.
        xlim: limite do módulo de cada componente da posição.

    """

    w_inicial: float
    w_final: float
    forma_inercia: FormaInercia
    c1: float
    c1_final: float
    c2: float
    c2_final: float
    vmax: float
    xlim: float

    def __post_init__(self) -> None:
        """Confere a forma da inércia."""
        if self.forma_inercia not in FORMAS_INERCIA:
            raise ValueError(f"forma_inercia deve ser uma de {FORMAS_INERCIA}, não {self.forma_inercia!r}")


@dataclass(frozen=True)
class Codificacao:
    """O que a partícula decide e como o bloco de abertura vira bits.

    Attributes:
        usar_prioridade: se ``True``, a partícula tem também um bloco de prioridade dos clientes; se ``False``, ela
            só decide ``y`` e os clientes são atendidos numa ordem fixa.
        ordem_fixa: a ordem fixa do PSO sem prioridade: ``"demanda"`` (maior demanda primeiro) ou ``"custo"``
            (menor custo mínimo de transporte primeiro). Sem efeito quando ``usar_prioridade`` é ``True``.
        abertura_por_velocidade: se ``True``, o bloco de abertura é o PSO binário clássico: a posição é o bit
            (0 ou 1) sorteado com probabilidade ``sig(v)``. Se ``False``, a posição é contínua e o bit é sorteado
            com probabilidade ``sig(x)``.

    """

    usar_prioridade: bool
    ordem_fixa: OrdemFixa
    abertura_por_velocidade: bool

    def __post_init__(self) -> None:
        """Confere a ordem fixa."""
        if self.ordem_fixa not in ORDENS_FIXAS:
            raise ValueError(f"ordem_fixa deve ser uma de {ORDENS_FIXAS}, não {self.ordem_fixa!r}")


@dataclass(frozen=True)
class BuscaLocalGbest:
    """PSO híbrido: busca local de primeira melhora na solução do gbest sempre que ele melhora.

    Attributes:
        passadas: máximo de passadas de cada busca local.
        fechamento: se ``True``, a busca local também tenta fechar facilidades (realoca toda a demanda de uma
            facilidade para as outras abertas).

    """

    passadas: int
    fechamento: bool


@dataclass(frozen=True)
class Reinicio:
    """Reinicialização por estagnação.

    Attributes:
        limite: reinicializa as piores partículas quando o gbest fica tantas iterações sem melhorar.
        fracao: fração das partículas reinicializadas (a melhor é preservada).

    """

    limite: int
    fracao: float


@dataclass(frozen=True)
class ParametrosPSO:
    """Configuração de uma variante do PSO.

    Attributes:
        n_particulas: tamanho do enxame.
        max_iter: limite de iterações (``None`` = sem limite). Sem limite de tempo, também define o ritmo de queda
            da inércia.
        max_sem_melhoria: para após tantas iterações sem melhorar o gbest (``None`` = sem limite).
        dinamica: equações de movimento.
        codificacao: representação da partícula.
        busca_local: busca local no gbest (``None`` = PSO puro).
        reinicio: reinicialização por estagnação (``None`` = nunca reinicia).
        relink: path relinking periódico no vetor de abertura (``None`` = desligado).
        path_relinking: path relinking nas alocações ao fim do prazo (``None`` = desligado).

    """

    n_particulas: int
    max_iter: int | None
    max_sem_melhoria: int | None
    dinamica: Dinamica
    codificacao: Codificacao
    busca_local: BuscaLocalGbest | None = None
    reinicio: Reinicio | None = None
    relink: RelinkAberturas | None = None
    path_relinking: PathRelinking | None = None

    def __post_init__(self) -> None:
        """Recusa a combinação que o PSO não trata: path relinking periódico com o PSO binário."""
        periodico = self.path_relinking is not None and self.path_relinking.periodicos > 0
        if periodico and self.codificacao.abertura_por_velocidade:
            raise ValueError("path relinking periódico não funciona com abertura_por_velocidade")
