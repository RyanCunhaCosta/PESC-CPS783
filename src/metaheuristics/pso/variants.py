"""As três variantes do PSO comparadas no trabalho.

========  ===================================  ==========================================
Sigla     Partícula                            Busca local
========  ===================================  ==========================================
PSO-Y     só abertura ``y`` (variante padrão)  não; clientes em ordem fixa (maior demanda)
PSO-P     abertura ``y`` + prioridade          não
PSO-H     abertura ``y`` + prioridade          sim, no gbest (PSO híbrido)
========  ===================================  ==========================================

As três formam uma sequência de ablação: PSO-Y → PSO-P mede o efeito do bloco de
prioridade (a busca sobre a ordem dos clientes), e PSO-P → PSO-H mede o efeito
da busca local. Na toy, PSO-Y não acha solução viável, PSO-P para em 7962 e
PSO-H chega ao ótimo (7932).

Para criar uma variante nova, basta acrescentar uma entrada em
``VARIANTES_PSO`` com os parâmetros desejados; ela passa a ser aceita por
``cflp-rodar --mh <SIGLA>`` com a sigla escolhida (o catálogo de
``src/evaluation/experiments/catalog.py`` registra todas as entradas daqui).
"""

from src.metaheuristics.pso.parameters import ParametrosPSO

VARIANTES_PSO: dict[str, ParametrosPSO] = {
    "PSO-Y": ParametrosPSO(usar_prioridade=False, busca_local=False),
    "PSO-P": ParametrosPSO(usar_prioridade=True, busca_local=False),
    "PSO-H": ParametrosPSO(usar_prioridade=True, busca_local=True),
}
"""Variantes do PSO pela sigla usada nas tabelas."""
