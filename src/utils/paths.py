"""Caminhos das pastas de dados e a lista das instâncias do trabalho.

Os caminhos são calculados a partir da posição deste arquivo
(``<raiz>/src/utils/paths.py``), então funcionam seja qual for a pasta de onde o
código é executado (raiz, ``notebooks/``, testes). Se este arquivo mudar de pasta,
o índice de ``parents`` precisa mudar junto.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
"""Raiz do repositório."""

DIR_INSTANCIAS = RAIZ / "data" / "inputs"
"""Arquivos de instância (``I_50.txt`` a ``I_1000.txt`` e ``toy.txt``)."""

DIR_RODADAS = RAIZ / "data" / "outputs" / "runs"
"""Um arquivo JSON por rodada: ``<variante>/<instância>/seed_XX.json``.

Pastas que começam por ``_`` (como ``_replaced/``, com rodadas substituídas guardadas só como registro) não são
lidas pela tabela-resumo."""

DIR_TABELAS = RAIZ / "data" / "outputs" / "tables"
"""Tabelas-resumo geradas a partir das rodadas (``summary.csv`` e ``summary.md``)."""

INSTANCIAS_TRABALHO: list[str] = [
    "I_50",
    "I_100",
    "I_150",
    "I_200",
    "I_250",
    "I_300",
    "I_400",
    "I_500",
    "I_600",
    "I_700",
    "I_800",
    "I_900",
    "I_1000",
]
"""As 13 instâncias do trabalho, em ordem crescente de tamanho."""
