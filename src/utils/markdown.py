"""Tabelas em Markdown, usadas pela tabela-resumo e pelo índice das variantes."""

from collections.abc import Collection, Iterable


def tabela_markdown(cabecalho: list[str], linhas: Iterable[list[str]], a_direita: Collection[str] = ()) -> str:
    """Monta uma tabela Markdown.

    Args:
        cabecalho: títulos das colunas.
        linhas: células já formatadas, uma lista por linha.
        a_direita: colunas alinhadas à direita (as numéricas); as demais ficam à esquerda.

    """
    separador = "|" + "|".join("---:" if coluna in a_direita else "---" for coluna in cabecalho) + "|"
    texto = ["| " + " | ".join(cabecalho) + " |", separador]
    texto.extend("| " + " | ".join(celulas) + " |" for celulas in linhas)
    return "\n".join(texto)
