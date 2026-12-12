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
``PARAMETROS``. Os parâmetros derivam do baseline com ``dataclasses.replace``, importando o módulo do baseline
como ``baseline`` (um teste confere que ele é o do docstring); só as raízes (``g_pso_y_w_9to4_lin`` e ``g_ts``)
declaram a configuração inteira. Os grupos opcionais (``busca_local``, ``reinicio``, ``relink`` e
``path_relinking``) ficam ``None`` quando o recurso está desligado.

O catálogo roda a variante com a metaheurística do tipo de ``PARAMETROS`` (``pso`` ou ``busca_tabu``). Declare
``executar(inst, semente, tempo_limite)`` só quando a variante tem protocolo próprio (por exemplo, prazo diferente
ou etapas combinadas); nesse caso declare também ``PROTOCOLO``, um dict com o que muda no protocolo, que aparece na
ficha da variante (``cflp-variants``). Este arquivo começa por ``_`` e por isso não é carregado como experimento.

Variante só planejada: crie o arquivo com o docstring (mais as seções ``Status``, ``Configuração prevista`` e
``Pendente``), ``NOME`` e ``IMPLEMENTADO = False``, sem ``CONSTRUTIVA``, ``PARAMETROS`` nem ``executar``. Ela
fica fora do ``cflp-run``. Para implementá-la, declare o molde completo e apague ``IMPLEMENTADO = False``.
"""

from dataclasses import replace

from src.experiments.variants import g_pso_yp_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.parameters import BuscaLocalGbest

NOME = "G-PSO-YPL-w_9to4_lin"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, busca_local=BuscaLocalGbest(passadas=5, fechamento=False))
