"""Um arquivo por variante testada (nome canônico da taxonomia em minúsculas, com ``_`` no lugar de ``-``).

Cada arquivo declara, nesta ordem: ``NOME``, ``CONSTRUTIVA`` e ``PARAMETROS`` (todos os campos, sem valores
padrão) e, por fim, a função ``executar``, que só junta as peças. Variantes só planejadas têm ``IMPLEMENTADO =
False`` e não têm ``CONSTRUTIVA``, ``PARAMETROS`` nem ``executar``. Arquivos cujo nome começa com ``_`` (como
``_modelo.py``) não são carregados.

O catálogo (``src/evaluation/campaign/catalog.py``) descobre os arquivos desta pasta sozinho: para acrescentar uma
variante, copie ``_modelo.py``. A lista gerada está em ``experiments/index.md``.
"""
