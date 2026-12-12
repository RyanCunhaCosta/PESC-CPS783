"""PSO híbrido partindo da gulosa por demanda decrescente.

Hipótese: H1 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: construtiva `D` (gulosa por demanda decrescente) em vez de `G` (gulosa por custo de transporte).
Autor: Ryan Costa, 2026-12-04

Nocional
    A gulosa atual atende os clientes do mais barato ao mais caro, o que é míope quanto à capacidade: pode
    esgotar facilidades baratas com clientes pequenos e dividir os grandes. Atender primeiro os clientes de
    maior demanda reduz o desperdício de capacidade e a divisão de clientes entre facilidades.

Objetivo
    Medir se a partícula semente e o BIni vindos da gulosa por demanda melhoram o PSO-YPL (H1).

Implementação
    Construtiva `demanda` (src/heuristics/constructive/demand.py), que é a partícula semente e o BIni. Mesmos
    parâmetros do baseline.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import demanda
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "D-PSO-YPL-w_9to4_lin"

CONSTRUTIVA = demanda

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
