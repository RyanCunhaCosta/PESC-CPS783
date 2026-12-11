"""Parâmetros do PSO e a origem dos valores de referência.

Os campos não têm valores padrão: cada experimento (``experiments/variants/``) declara todos, para que a
configuração completa fique visível no próprio arquivo. Valores de referência usados nas variantes
atuais:

- ``n_particulas = 30``: estudo de tamanho do enxame feito durante o desenvolvimento:
  de 10 a 100 partículas, as diferenças não foram estatisticamente significativas.
- ``c1 = c2 = 2,0``: Kennedy e Eberhart (1995); slide 14 do tema 10.
- ``vmax = 4,0``: slide 15 do tema 10 (mesmo valor do PSO binário).
- ``w_inicial = 0,9`` e ``w_final = 0,4``: inércia decrescente de Shi e Eberhart (1998); slide 16.
- ``xlim = 10,0``: limite da posição no PSO binário da mochila visto em aula.
- ``max_iter = 300`` e ``max_sem_melhoria = 50``: suficientes na toy (usados nos testes). Nos
  experimentos, a parada é só por tempo e esses dois limites ficam em ``None``.
- ``reinicio_limite = 100`` e ``reinicio_fracao = 0,4``: o artigo de referência usa 10 iterações e 40%, mas ele roda só
  10 iterações no total. Com parada por tempo, o PSO faz milhares de iterações e o gbest passa mais de 99% delas em
  sequências sem melhoria de 10 ou mais iterações (medido na I_50 e na I_300); 100 iterações deixam o reinício raro o
  bastante para o enxame convergir entre um reinício e outro.
"""

from dataclasses import dataclass

FORMAS_INERCIA = ("lin", "exp", "quad", "adapt")
"""Perfis de inércia: linear, exponencial, quadrática e adaptativa (ver ``dynamics.py``)."""

ORDENS_FIXAS = ("demanda", "custo")
"""Ordem fixa de atendimento dos clientes no PSO sem prioridade (ver ``representation.py``)."""


@dataclass(frozen=True)
class ParametrosPSO:
    """Configuração de uma variante do PSO.

    Attributes:
        n_particulas: tamanho do enxame.
        max_iter: limite de iterações (``None`` = sem limite). Sem limite de
            tempo, também define o ritmo de queda da inércia.
        max_sem_melhoria: para após tantas iterações sem melhorar o gbest
            (``None`` = sem limite).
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
        usar_prioridade: se ``True``, a partícula tem também um bloco de
            prioridade dos clientes; se ``False``, ela só decide ``y`` e os
            clientes são atendidos numa ordem fixa.
        ordem_fixa: a ordem fixa do PSO sem prioridade: ``"demanda"`` (maior demanda primeiro) ou ``"custo"``
            (menor custo mínimo de transporte primeiro). Sem efeito quando ``usar_prioridade`` é ``True``.
        abertura_por_velocidade: se ``True``, o bloco de abertura é o PSO binário clássico: a posição é o bit
            (0 ou 1) sorteado com probabilidade ``sig(v)``. Se ``False``, a posição é contínua e o bit é sorteado
            com probabilidade ``sig(x)``.
        busca_local: se ``True`` (PSO híbrido), aplica busca local no gbest
            sempre que ele melhora.
        fechamento_na_busca_local: se ``True``, a busca local também tenta fechar facilidades (realoca toda a
            demanda de uma facilidade para as outras abertas). Só vale com ``busca_local``.
        passadas_busca_local: máximo de passadas de cada busca local.
        reinicio_limite: reinicializa as piores partículas quando o gbest fica tantas iterações sem melhorar
            (``None`` = nunca reinicia).
        reinicio_fracao: fração das partículas reinicializadas (a melhor é preservada).
        relink_periodo: a cada tantas iterações, faz path relinking entre soluções elite (``None`` = desligado).
        relink_elites: tamanho do conjunto de soluções elite.
        relink_pontos: máximo de soluções intermediárias avaliadas em cada caminho.
        path_relinking: se ``True``, depois do prazo ``J`` da metaheurística roda o path relinking sobre a lista
            elite (até ``J/10`` segundos a mais; ver ``src/heuristics/path_relinking``).
        pr_elite: capacidade da lista elite do path relinking (padrão 20, o valor do documento do grupo).
        pr_guia: guia do path relinking: ``"distante"`` (a mais distante da inicial, como no documento) ou
            ``"aleatoria"`` (sorteada entre as outras da elite; controle da escolha da guia).
        pr_periodico: quantos path relinkings extras rodam dentro do prazo ``J`` (0 = só o final); o i-ésimo
            começa em ``i/(n+1)`` de ``J`` e usa até ``J/10/(n+1)`` segundos, que saem do tempo do enxame.

    """

    n_particulas: int
    max_iter: int | None
    max_sem_melhoria: int | None
    w_inicial: float
    w_final: float
    forma_inercia: str
    c1: float
    c1_final: float
    c2: float
    c2_final: float
    vmax: float
    xlim: float
    usar_prioridade: bool
    ordem_fixa: str
    abertura_por_velocidade: bool
    busca_local: bool
    fechamento_na_busca_local: bool
    passadas_busca_local: int
    reinicio_limite: int | None
    reinicio_fracao: float
    relink_periodo: int | None
    relink_elites: int
    relink_pontos: int
    path_relinking: bool = False
    pr_elite: int = 20
    pr_guia: str = "distante"
    pr_periodico: int = 0
