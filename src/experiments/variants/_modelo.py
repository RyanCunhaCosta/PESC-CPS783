"""Título de uma linha: o que esta variante é.

Hipótese: H# (experiments/hypotheses.md), ou "nenhuma (base)"
Baseline: nome canônico da variante de comparação, ou n/a
Diferença: uma frase dizendo o que muda em relação ao baseline.
Autor: nome, AAAA-MM-DD

Nocional
    Por que esta combinação deveria funcionar (o mecanismo esperado).

Objetivo
    O que o experimento quer medir.

Referências
    - Autor (ano). Título. Veículo. Arquivo: docs/articles/... (se houver).

Para criar uma variante nova: copie este arquivo para ``src/experiments/variants/<nome_canonico>.py`` (nome canônico
em minúsculas, com ``-`` trocado por ``_``), preencha o docstring e declare ``NOME``, ``CONSTRUTIVA`` e
``PARAMETROS`` por inteiro. Este arquivo começa por ``_`` e por isso não é carregado como experimento.

Variante só planejada: crie o arquivo com o docstring (mais as seções ``Status``, ``Configuração prevista`` e
``Pendente``), ``NOME`` e ``IMPLEMENTADO = False``, sem ``CONSTRUTIVA``, ``PARAMETROS`` nem ``executar``. Ela
fica fora do ``cflp-run``. Para implementá-la, declare o molde completo e apague ``IMPLEMENTADO = False``.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_9to4_lin"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=30,
    max_iter=None,
    max_sem_melhoria=None,
    w_inicial=0.9,
    w_final=0.4,
    forma_inercia='lin',
    c1=2.0,
    c1_final=2.0,
    c2=2.0,
    c2_final=2.0,
    vmax=4.0,
    xlim=10.0,
    usar_prioridade=True,
    ordem_fixa='demanda',
    abertura_por_velocidade=False,
    busca_local=True,
    fechamento_na_busca_local=False,
    passadas_busca_local=5,
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
