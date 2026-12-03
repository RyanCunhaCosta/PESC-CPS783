"""Leitura dos arquivos de instância no formato do enunciado.

O formato é o ``.dat`` do MiniZinc/OPL usado pela professora::

    Facilidades = 4;
    Clientes = 10;
    Capacidades = [95, 30, 30, 35];
    ...
    CustosTransporte = [| 23, 70, 45, 65 | 43, 39, 37, 36 | ... |];
    Conflitos = 3;
    ParesConflitantes = [| 2, 5 | 1, 7 | 4, 6 |];

As funções de extração são as do notebook da professora, separadas em funções e com
os tipos anotados.
"""

import re
from pathlib import Path

from src.domain.instance import Instance
from src.utils.paths import DIR_INSTANCIAS


def _extrair_inteiro(texto: str, nome: str) -> int:
    """Lê um campo inteiro, como ``Facilidades = 50;``.

    Raises:
        ValueError: se o campo não existir ou estiver mal formatado.

    """
    match = re.search(rf"\b{nome}\s*=\s*(-?\d+)\s*;", texto)
    if not match:
        raise ValueError(f"Campo inteiro '{nome}' não encontrado ou mal formatado.")
    return int(match.group(1))


def _extrair_vetor(texto: str, nome: str) -> list[int]:
    """Lê um vetor, como ``Demandas = [10, 20, 8];``.

    Raises:
        ValueError: se o campo não existir ou estiver mal formatado.

    """
    match = re.search(rf"\b{nome}\s*=\s*\[(.*?)\]\s*;", texto, re.DOTALL)
    if not match:
        raise ValueError(f"Vetor '{nome}' não encontrado ou mal formatado.")
    conteudo = match.group(1).strip()
    if not conteudo:
        return []
    return [int(x.strip()) for x in conteudo.split(",") if x.strip()]


def _extrair_matriz(texto: str, nome: str, aceita_vazia: bool = False) -> list[list[int]]:
    """Lê uma matriz no formato ``[| a, b | c, d |]``.

    Args:
        texto: conteúdo do arquivo.
        nome: nome do campo.
        aceita_vazia: se ``True``, ``Campo = [];`` devolve lista vazia.

    Raises:
        ValueError: se o campo não existir ou estiver mal formatado.

    """
    match = re.search(rf"\b{nome}\s*=\s*\[\|(.*?)\|\]\s*;", texto, re.DOTALL)
    if not match:
        if aceita_vazia and re.search(rf"\b{nome}\s*=\s*\[\s*\]\s*;", texto):
            return []
        raise ValueError(f"Matriz '{nome}' não encontrada ou mal formatada.")
    matriz: list[list[int]] = []
    for linha in match.group(1).split("|"):
        numeros = [int(x.strip()) for x in linha.split(",") if x.strip()]
        if numeros:
            matriz.append(numeros)
    return matriz


def parse_instance_text(texto: str, nome: str = "instancia") -> Instance:
    """Monta uma ``Instance`` a partir do texto de um arquivo de instância.

    Args:
        texto: conteúdo completo do arquivo.
        nome: identificador da instância.

    Returns:
        A instância validada.

    """
    return Instance(
        n_facilidades=_extrair_inteiro(texto, "Facilidades"),
        n_clientes=_extrair_inteiro(texto, "Clientes"),
        capacidades=_extrair_vetor(texto, "Capacidades"),
        custos_fixos=_extrair_vetor(texto, "CustosFixos"),
        demandas=_extrair_vetor(texto, "Demandas"),
        custos_transporte=_extrair_matriz(texto, "CustosTransporte"),
        n_conflitos=_extrair_inteiro(texto, "Conflitos"),
        pares_conflitantes=_extrair_matriz(texto, "ParesConflitantes", aceita_vazia=True),
        nome=nome,
    )


def load_instance_from_txt(caminho: str | Path) -> Instance:
    """Lê um arquivo de instância (mesmo nome de função do notebook da professora).

    Args:
        caminho: caminho do arquivo ``.txt``.

    Returns:
        A instância, com ``nome`` igual ao nome do arquivo sem extensão.

    """
    caminho = Path(caminho)
    return parse_instance_text(caminho.read_text(encoding="utf-8"), nome=caminho.stem)


def carregar_instancia(nome: str) -> Instance:
    """Lê uma instância de ``data/inputs`` pelo nome.

    Args:
        nome: nome sem extensão, por exemplo ``"I_50"`` ou ``"toy"``.

    """
    return load_instance_from_txt(DIR_INSTANCIAS / f"{nome}.txt")
