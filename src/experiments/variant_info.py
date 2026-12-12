"""Inventário das variantes: fichas lidas dos arquivos de ``src/experiments/variants/``, tabelas e diferenças.

Tudo aqui é derivado dos próprios arquivos (o ``NOME`` e as linhas padronizadas do docstring), então a
documentação gerada nunca se afasta do que está em ``src/experiments/variants/``:

- ``fichas()``: uma ficha por arquivo (nome, alias, campos da taxonomia, hipótese, baseline, status);
- ``tabela_markdown()`` e ``documento_markdown()``: as tabelas de ``experiments/index.md``;
- ``selecionar_por_hipotese()``: as variantes de uma hipótese (mais os baselines), para ``cflp-run --hypothesis``;
- ``relatorio_diferenca()``: o que muda entre duas configurações (``cflp-diff``).

O formato do nome está em ``experiments/taxonomy.md``.
"""

import re
from dataclasses import asdict, dataclass
from types import ModuleType
from typing import Any

from src.experiments.catalog import TODOS, esta_implementado

INERCIA_PADRAO = "w_9to4_lin"
CONSTRUTIVA_PADRAO = "G"
CABECALHO_DOCUMENTO = (
    "<!-- Gerado por `uv run cflp-variants` a partir de `src/experiments/variants/`. Não edite à mão. -->"
)


@dataclass(frozen=True)
class Ficha:
    """O que se sabe de uma variante sem executá-la.

    Attributes:
        nome: nome canônico (``NOME`` do arquivo).
        titulo: primeira linha do docstring.
        hipotese: código da hipótese (``"H9"``) ou ``None`` se for uma base.
        baseline: nome do baseline ou ``None``.
        diferenca: frase do docstring dizendo o que muda em relação ao baseline.
        implementado: ``False`` para os esqueletos (``IMPLEMENTADO = False``).
        construtiva: ``G``, ``D`` ou ``R``.
        algoritmo: ``TS`` ou ``PSO``.
        estrutura: ``Y``, ``YP`` ou ``YPL`` (só PSO).
        inercia: perfil de inércia (só PSO).
        extras: tokens extras, em ordem alfabética.

    """

    nome: str
    titulo: str
    hipotese: str | None
    baseline: str | None
    diferenca: str
    implementado: bool
    construtiva: str
    algoritmo: str
    estrutura: str | None
    inercia: str | None
    extras: tuple[str, ...]

    @property
    def status(self) -> str:
        """``"implementada"`` ou ``"planejada"``."""
        return "implementada" if self.implementado else "planejada"

    @property
    def alias(self) -> str:
        """Nome curto para gráficos: o algoritmo e, entre parênteses, só o que difere do padrão."""
        base = self.algoritmo if self.estrutura is None else f"{self.algoritmo}-{self.estrutura}"
        desvios: list[str] = []
        if self.construtiva != CONSTRUTIVA_PADRAO:
            desvios.append(self.construtiva)
        if self.inercia is not None and self.inercia != INERCIA_PADRAO:
            desvios.append(self.inercia.removeprefix("w_"))
        desvios.extend(self.extras)
        return f"{base}({'+'.join(desvios)})" if desvios else base


def _valor(doc: str, prefixo: str) -> str:
    """Valor de uma linha ``Chave: valor`` do docstring."""
    for linha in doc.splitlines():
        if linha.startswith(prefixo):
            return linha.split(":", 1)[1].strip()
    raise ValueError(f"linha '{prefixo}' não encontrada no docstring")


def _secao(doc: str, titulo: str) -> list[str]:
    """Linhas de uma seção do docstring (do título até a próxima linha sem recuo)."""
    linhas = doc.splitlines()
    if titulo not in [linha.strip() for linha in linhas]:
        return []
    inicio = [linha.strip() for linha in linhas].index(titulo) + 1
    corpo: list[str] = []
    for linha in linhas[inicio:]:
        if linha and not linha.startswith(" "):
            break
        corpo.append(linha.strip())
    return [linha for linha in corpo if linha]


def campos_do_nome(nome: str) -> dict[str, Any]:
    """Decompõe um nome canônico nos campos da taxonomia (ida e volta com ``montar_nome``)."""
    partes = nome.split("-")
    if partes[1] == "PSO":
        return {
            "construtiva": partes[0],
            "algoritmo": "PSO",
            "estrutura": partes[2],
            "inercia": partes[3],
            "extras": tuple(partes[4:]),
        }
    return {
        "construtiva": partes[0],
        "algoritmo": "TS",
        "estrutura": None,
        "inercia": None,
        "extras": tuple(partes[2:]),
    }


def montar_nome(
    construtiva: str, algoritmo: str, estrutura: str | None, inercia: str | None, extras: tuple[str, ...]
) -> str:
    """Monta o nome canônico a partir dos campos."""
    miolo = [algoritmo] if estrutura is None else [algoritmo, estrutura, inercia or ""]
    return "-".join([construtiva, *miolo, *extras])


def _ficha(modulo: ModuleType) -> Ficha:
    doc = modulo.__doc__ or ""
    hipotese = _valor(doc, "Hipótese:").split()[0]
    baseline = _valor(doc, "Baseline:")
    return Ficha(
        nome=modulo.NOME,
        titulo=doc.strip().splitlines()[0],
        hipotese=None if hipotese.lower().startswith("nenhuma") else hipotese,
        baseline=None if baseline == "n/a" else baseline,
        diferenca=_valor(doc, "Diferença:"),
        implementado=esta_implementado(modulo),
        **campos_do_nome(modulo.NOME),
    )


def fichas() -> list[Ficha]:
    """Uma ficha por arquivo de ``src/experiments/variants/``, na ordem do catálogo (nome, sem diferenciar caixa)."""
    return [_ficha(modulo) for modulo in TODOS.values()]


def _codigo_numerico(hipotese: str) -> int:
    return int(re.sub(r"\D", "", hipotese))


# ---------------------------------------------------------------------------
# Tabelas
# ---------------------------------------------------------------------------


def _linha_tabela(f: Ficha) -> str:
    extras = ", ".join(f.extras) if f.extras else "n/a"
    celulas = [
        f"`{f.nome}`",
        f"`{f.alias}`",
        f.construtiva,
        f.algoritmo,
        f.estrutura or "n/a",
        f.inercia or "n/a",
        extras,
        f.hipotese or "base",
        f"`{f.baseline}`" if f.baseline else "n/a",
        f.status,
    ]
    return "| " + " | ".join(celulas) + " |"


def tabela_markdown() -> str:
    """Tabela de nomes de todas as variantes, ordenada pelo nome."""
    cabecalho = ["Nome", "Alias", "Constr.", "Alg.", "Estrutura", "Inércia", "Extras", "Hipótese", "Baseline", "Status"]
    linhas = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    linhas.extend(_linha_tabela(f) for f in fichas())
    return "\n".join(linhas)


def por_hipotese_markdown() -> str:
    """Seção com as variantes de cada hipótese e a diferença declarada em relação ao baseline."""
    grupos: dict[str, list[Ficha]] = {}
    for f in fichas():
        if f.hipotese is not None:
            grupos.setdefault(f.hipotese, []).append(f)
    blocos = []
    for codigo in sorted(grupos, key=_codigo_numerico):
        linhas = [f"### {codigo}", ""]
        for f in grupos[codigo]:
            linhas.append(f"- `{f.nome}` ({f.status}): {f.diferenca}")
        blocos.append("\n".join(linhas))
    return "\n\n".join(blocos)


def documento_markdown() -> str:
    """Conteúdo completo de ``experiments/index.md``."""
    todas = fichas()
    implementadas = sum(f.implementado for f in todas)
    return (
        f"{CABECALHO_DOCUMENTO}\n\n"
        "# Variantes\n\n"
        f"{len(todas)} variantes: {implementadas} implementadas e {len(todas) - implementadas} planejadas. "
        "A convenção dos nomes está em `experiments/taxonomy.md`, as hipóteses em "
        "`experiments/hypotheses.md` e o plano em `experiments/plan.md`. "
        "Cada linha vem de um arquivo de `src/experiments/variants/`.\n\n"
        "O alias é o nome curto para gráficos: o algoritmo e, entre parênteses, só o que difere do padrão "
        "(construtiva `G`, inércia `w_9to4_lin`, sem extras).\n\n"
        "## Tabela de nomes\n\n"
        f"{tabela_markdown()}\n\n"
        "## Por hipótese\n\n"
        f"{por_hipotese_markdown()}\n"
    )


# ---------------------------------------------------------------------------
# Seleção por hipótese e diferença entre configurações
# ---------------------------------------------------------------------------


def selecionar_por_hipotese(codigos: list[str]) -> tuple[list[str], list[str]]:
    """Variantes das hipóteses pedidas, mais os baselines delas.

    Args:
        codigos: códigos como ``["H8", "H9"]``.

    Returns:
        Os nomes que podem rodar (implementados, em ordem de nome) e os planejados que foram pedidos.

    Raises:
        KeyError: se um código não tiver nenhuma variante.

    """
    pedidos = {c.upper() for c in codigos}
    todas = {f.nome: f for f in fichas()}
    escolhidas = [f for f in todas.values() if f.hipotese in pedidos]
    ausentes = pedidos - {f.hipotese for f in escolhidas}
    if ausentes:
        raise KeyError(f"Nenhuma variante para a hipótese {', '.join(sorted(ausentes))}")
    nomes = {f.nome for f in escolhidas} | {f.baseline for f in escolhidas if f.baseline}
    rodaveis = sorted((n for n in nomes if todas[n].implementado), key=str.lower)
    planejadas = sorted((n for n in nomes if not todas[n].implementado), key=str.lower)
    return rodaveis, planejadas


def configuracao(nome: str) -> dict[str, Any]:
    """A configuração completa de uma variante implementada: construtiva, parâmetros e ``PROTOCOLO``.

    ``PROTOCOLO`` (opcional, dicionário no módulo da variante) guarda o que muda fora dos parâmetros do algoritmo,
    como o fator do prazo ou a divisão do prazo em etapas.

    Raises:
        ValueError: se a variante for só planejada (não tem configuração declarada).

    """
    modulo = TODOS[nome]
    if not esta_implementado(modulo):
        raise ValueError(f"{nome} é só planejada: não há configuração declarada")
    return {"construtiva": modulo.CONSTRUTIVA.__name__, **achatar(asdict(modulo.PARAMETROS)), **getattr(modulo, "PROTOCOLO", {})}


def achatar(parametros: dict[str, Any], prefixo: str = "") -> dict[str, Any]:
    """Parâmetros aninhados em um nível só, com os nomes compostos: ``{"dinamica": {"c1": 2}}`` → ``{"dinamica.c1": 2}``.

    Um recurso desligado (``None``) fica como uma entrada só (``"reinicio": None``).
    """
    plano: dict[str, Any] = {}
    for chave, valor in parametros.items():
        if isinstance(valor, dict):
            plano |= achatar(valor, f"{prefixo}{chave}.")
        else:
            plano[f"{prefixo}{chave}"] = valor
    return plano


def diferenca(a: str, b: str) -> list[tuple[str, Any, Any]]:
    """Campos da configuração que diferem entre duas variantes implementadas: ``(campo, valor_a, valor_b)``."""
    ca, cb = configuracao(a), configuracao(b)
    return [(campo, ca.get(campo), cb.get(campo)) for campo in {**ca, **cb} if ca.get(campo) != cb.get(campo)]


def relatorio_diferenca(a: str, b: str | None = None) -> str:
    """Texto do comando ``cflp-diff``.

    Args:
        a: uma variante.
        b: a outra; se ``None``, usa o baseline declarado de ``a`` (e ``a`` passa a ser o lado B).

    Raises:
        KeyError: se um nome não existir ou ``a`` não tiver baseline.

    """
    if a not in TODOS or (b is not None and b not in TODOS):
        desconhecido = a if a not in TODOS else b
        raise KeyError(f"Variante desconhecida: {desconhecido}")
    por_nome = {f.nome: f for f in fichas()}
    if b is None:
        baseline = por_nome[a].baseline
        if baseline is None:
            raise KeyError(f"{a} não tem baseline declarado; informe a outra variante")
        a, b = baseline, a
    fa, fb = por_nome[a], por_nome[b]
    linhas = [f"A: {a} ({fa.status})", f"B: {b} ({fb.status})", f"Diferença declarada em B: {fb.diferenca}", ""]
    if not (fa.implementado and fb.implementado):
        faltante = [n for n, f in ((a, fa), (b, fb)) if not f.implementado]
        linhas.append(f"Sem comparação de parâmetros: {', '.join(faltante)} é só planejada.")
        for nome in faltante:
            prevista = _secao(TODOS[nome].__doc__ or "", "Configuração prevista")
            if prevista:
                linhas.append(f"Configuração prevista de {nome}:")
                linhas.extend(f"  {item}" for item in prevista)
        return "\n".join(linhas)
    mudancas = diferenca(a, b)
    if not mudancas:
        linhas.append("Configurações idênticas (a diferença declarada não aparece nos parâmetros).")
    for campo, valor_a, valor_b in mudancas:
        linhas.append(f"{campo}: {valor_a!r} -> {valor_b!r}")
    return "\n".join(linhas)
