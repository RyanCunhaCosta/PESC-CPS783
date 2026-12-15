"""GIFs da apresentação: os movimentos de cada método numa instância de brinquedo.

Gera em ``docs/presentation/figures/`` (GIF animada + PNG do primeiro e do último quadro) e, em
``docs/presentation/figures/steps/``, a mesma animação cortada em etapas para os slides: ``<nome>_<k>.mp4`` toca uma
vez e para no último quadro, e ``<nome>_<k>.png`` é a capa (o primeiro quadro). O último quadro de uma etapa é o
primeiro da seguinte. Etapa sem movimento sai só como PNG.

- ``greedy``: a construção gulosa, uma facilidade por vez;
- ``ts_n1``: vizinhança N1 (realocação) da Busca Tabu;
- ``ts_n2``: vizinhança N2 com troca única (total ou parcial, a melhor das duas);
- ``ts_tabu``: iterações da Busca Tabu com a lista tabu;
- ``pso_decoder``: o decodificador do PSO, da posição da partícula à solução ``(y, X)``;
- ``ypl_local_search``: a busca local de primeira melhora do PSO-YPL, com fechamento;
- ``path_relinking``: o caminho da melhor solução da elite até a guia.

Os quadros não são desenhados à mão: cada um vem do código de ``src/`` rodando na instância de brinquedo (vizinhanças,
seleção tabu, núcleo da busca local, movimentos do path relinking). O decodificador é refeito passo a passo aqui, para
mostrar cada etapa, e o resultado é conferido com o ``Decodificador`` real. Todo quadro passa por ``eh_viavel`` e o
custo exibido é o de ``avaliacao``.

Uso::

    uv run --with imageio --with imageio-ffmpeg python docs/presentation/scripts/make_presentation_gifs.py
"""

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import imageio.v2 as imageio  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402
from numpy.typing import NDArray  # noqa: E402
from PIL import Image  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ))

from src.domain.feasibility import eh_viavel  # noqa: E402
from src.domain.instance import Instance  # noqa: E402
from src.domain.objective import avaliacao  # noqa: E402
from src.domain.solution import Solucao  # noqa: E402
from src.heuristics.constructive.greedy import solucao_gulosa  # noqa: E402
from src.heuristics.decoder.decoder import Decodificador  # noqa: E402
from src.heuristics.decoder.representation import Representacao, sigmoide  # noqa: E402
from src.heuristics.local_search.first_improvement import _estruturas_auxiliares, busca_local  # noqa: E402
from src.heuristics.local_search.first_improvement_kernel import (  # noqa: E402
    fechar_facilidade,
    realocar_cliente,
    trocar_a_partir_de,
)
from src.heuristics.neighborhoods.moves import Movimento  # noqa: E402
from src.heuristics.neighborhoods.neighborhood import aplicar_movimento, avaliar_vizinhanca  # noqa: E402
from src.heuristics.neighborhoods.state import EstadoBusca  # noqa: E402
from src.heuristics.relinking.allocation_space.n1_directed import melhor_n1, pares_direcionais  # noqa: E402
from src.heuristics.relinking.allocation_space.n2_directed import melhor_n2  # noqa: E402
from src.heuristics.relinking.allocation_space.path import _aplicar  # noqa: E402
from src.heuristics.relinking.elite import ListaElite  # noqa: E402
from src.metaheuristics.tabu_search.selection import escolher_movimento, primeiros_em_ordem  # noqa: E402
from src.metaheuristics.tabu_search.tabu_list import ListaTabu  # noqa: E402

SAIDA = RAIZ / "docs" / "presentation" / "figures"

# ---------------------------------------------------------------------------------------------------------------------
# Instância de brinquedo: 4 facilidades, 6 clientes, 2 pares em conflito (c1–c5 e c4–c5).
# Escolhida por busca: nela a Busca Tabu real mostra uma realocação parcial, uma troca parcial e um movimento tabu
# pulado nas primeiras iterações.
# ---------------------------------------------------------------------------------------------------------------------
CAPACIDADES = [6, 6, 11, 9]
CUSTOS_FIXOS = [30, 30, 33, 15]
DEMANDAS = [4, 2, 4, 6, 4, 2]
CUSTOS_TRANSPORTE = [[5, 2, 7, 9], [9, 6, 8, 4], [2, 5, 4, 6], [9, 3, 8, 2], [4, 8, 3, 7], [5, 5, 9, 8]]
CONFLITOS = [[4, 5], [1, 5]]  # base 1, como no arquivo de instância

# cores
CINZA = "#9aa0a6"
TEXTO = "#202124"
AZUL = "#1a73e8"
VERDE = "#188038"
VERMELHO = "#d93025"
LARANJA = "#e37400"
ROXO = "#8430ce"
FUNDO_FAC = "#e8f0fe"
FUNDO = "#FAFAFA"  # o mesmo fundo dos slides

LARGURA, ALTURA, DPI = 12.8, 7.2, 100
# figura compacta dos slides de etapa: sem título, legenda nem painel (esse texto vai para o slide, em tamanho
# legível); "q" = só o grafo, "w" = grafo + desenho extra (barras do decodificador, grades do path relinking)
ESCALA_COMPACTA = 1.35
LARGURA_Q, XMAX_Q = 7.68, 9.6
ESTADO = {"compacto": False}


def fs(tamanho: float) -> float:
    """Tamanho de fonte, maior na figura compacta."""
    return tamanho * ESCALA_COMPACTA if ESTADO["compacto"] else tamanho


QUADROS_TRANSICAO = 10
MS_TRANSICAO = 70
FPS_CLIPE = 25
MS_PAUSA_NO_CLIPE = 1100  # quadro parado no meio de uma etapa agrupada
MS_FIM_DO_CLIPE = 300  # o clipe para no último quadro, então a pausa final é curta


def instancia() -> Instance:
    """A instância de brinquedo."""
    return Instance(4, 6, CAPACIDADES, CUSTOS_FIXOS, DEMANDAS, CUSTOS_TRANSPORTE, len(CONFLITOS), CONFLITOS, "toy")


def c_(i: int) -> str:
    """Rótulo do cliente ``i`` (base 0) como na apresentação."""
    return f"c{i + 1}"


def f_(j: int) -> str:
    """Rótulo da facilidade ``j`` (base 0) como na apresentação."""
    return f"F{j + 1}"


# ---------------------------------------------------------------------------------------------------------------------
# Desenho
# ---------------------------------------------------------------------------------------------------------------------
@dataclass
class Linha:
    """Uma linha do painel da direita."""

    texto: str
    cor: str = TEXTO
    mono: bool = False
    negrito: bool = False
    tamanho: float = 12.5


@dataclass
class Quadro:
    """O que um quadro mostra (além do grafo clientes × facilidades)."""

    titulo: str
    legenda: str = ""
    painel: list[Linha] = field(default_factory=list)
    arestas: dict[tuple[int, int], str] = field(default_factory=dict)
    facilidades: dict[int, str] = field(default_factory=dict)
    clientes: dict[int, str] = field(default_factory=dict)
    bloqueios: list[tuple[int, int]] = field(default_factory=list)
    duracao: int = 2600
    extra: object = None  # função (ax) -> None, para desenhos próprios de cada GIF
    painel_y: float = 7.9
    texto_etapa: list[Linha] | None = None  # o que o slide da etapa mostra; ``None`` = o painel


def _pos_cliente(i: int, n: int) -> tuple[float, float]:
    return 1.5, 7.4 - i * (6.0 / max(n - 1, 1))


def _pos_facilidade(j: int, n: int) -> tuple[float, float]:
    return 6.6, 7.0 - j * (5.2 / max(n - 1, 1))


class Desenhista:
    """Renderiza quadros como imagens PIL."""

    def __init__(self, inst: Instance) -> None:
        self.inst = inst
        self.fig = plt.figure(figsize=(LARGURA, ALTURA), dpi=DPI, facecolor=FUNDO)
        self.fig_q = plt.figure(figsize=(LARGURA_Q, ALTURA), dpi=DPI, facecolor=FUNDO)
        self.fig_w = plt.figure(figsize=(LARGURA, ALTURA), dpi=DPI, facecolor=FUNDO)

    def custo(self, X: NDArray[np.int64], y: NDArray[np.int64]) -> tuple[int, int, int]:
        """(fixo, transporte, total) de uma solução, conferido com ``avaliacao``."""
        sol = Solucao(np.asarray(y, dtype=np.int64), np.asarray(X, dtype=np.int64))
        fixo = int((self.inst.custos_fixos * sol.y).sum())
        transp = int((self.inst.custos_transporte * sol.X).sum())
        total = avaliacao(sol, self.inst)
        assert fixo + transp == total
        assert eh_viavel(sol, self.inst) or sol.X.sum() < self.inst.demandas.sum(), "quadro inviável"
        return fixo, transp, total

    def render(
        self,
        X: NDArray[np.float64],
        y: NDArray[np.int64],
        q: Quadro,
        fichas: list[tuple[float, float, str, str]] | None = None,
        mostrar_custo: bool = True,
        rotulos: bool = True,
        compacto: bool = False,
    ) -> Image.Image:
        """Desenha um quadro e devolve a imagem (``compacto``: a versão dos slides de etapa)."""
        inst = self.inst
        ESTADO["compacto"] = compacto
        largo = not compacto or callable(q.extra)
        fig = self.fig if not compacto else (self.fig_w if largo else self.fig_q)
        xmax = 16 if largo else XMAX_Q
        fig.clf()
        ax = fig.add_axes((0, 0, 1, 1))
        ax.set_facecolor(FUNDO)
        ax.set_xlim(0, xmax)
        ax.set_ylim(0, 9)
        ax.axis("off")

        if not compacto:
            ax.text(0.4, 8.55, q.titulo, fontsize=20, fontweight="bold", color=TEXTO, va="center")
            if q.legenda:
                ax.text(0.4, 0.35, q.legenda, fontsize=13, color=TEXTO, va="center")

        carga = X.sum(axis=0)
        # conflitos: arcos tracejados à esquerda dos clientes
        for k, (a, b) in enumerate(inst.pares_conflitantes_0based):
            (xa, ya), (xb, yb) = _pos_cliente(a, inst.I), _pos_cliente(b, inst.I)
            curva = 0.55 + 0.35 * k
            t = np.linspace(0, 1, 40)
            xs = xa - 0.45 - curva * np.sin(np.pi * t)
            ys = ya + (yb - ya) * t
            ax.plot(xs, ys, ls="--", color=VERMELHO, lw=1.4, alpha=0.8)
        ax.text(0.2, 0.95 if not compacto else 0.3, "- - conflito", color=VERMELHO, fontsize=fs(10.5))

        # arestas
        usados: list[tuple[float, float]] = []
        for i in range(inst.I):
            xc, yc = _pos_cliente(i, inst.I)
            for j in range(inst.J):
                v = X[i, j]
                if v <= 1e-9:
                    continue
                xf, yf = _pos_facilidade(j, inst.J)
                cor = q.arestas.get((i, j), CINZA)
                ax.plot(
                    [xc + 0.42, xf - 1.25],
                    [yc, yf],
                    color=cor,
                    lw=1.0 + 1.1 * v,
                    alpha=0.85,
                    solid_capstyle="round",
                    zorder=1,
                )
                if rotulos:
                    # o primeiro ponto da aresta que não encosta num rótulo já desenhado (arestas que se cruzam)
                    for frac in (0.3, 0.18, 0.44, 0.58, 0.1, 0.7):
                        xm, ym = xc + 0.42 + frac * (xf - 1.25 - xc - 0.42), yc + frac * (yf - yc)
                        if all(abs(xm - a) > 0.6 or abs(ym - b) > 0.5 for a, b in usados):
                            break
                    usados.append((xm, ym))
                    ax.text(
                        xm,
                        ym,
                        f"{int(round(v))}",
                        fontsize=fs(11),
                        ha="center",
                        va="center",
                        color=cor if cor != CINZA else TEXTO,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=cor, lw=0.8),
                        zorder=3,
                    )
        # bloqueios
        for i, j in q.bloqueios:
            xc, yc = _pos_cliente(i, inst.I)
            xf, yf = _pos_facilidade(j, inst.J)
            ax.plot([xc + 0.42, xf - 1.25], [yc, yf], color=VERMELHO, lw=1.5, ls=":", zorder=1)
            ax.text(
                (xc + xf) / 2 - 0.4,
                (yc + yf) / 2,
                "✕",
                color=VERMELHO,
                fontsize=fs(17),
                ha="center",
                va="center",
                fontweight="bold",
                zorder=4,
            )

        # clientes
        for i in range(inst.I):
            xc, yc = _pos_cliente(i, inst.I)
            cor = q.clientes.get(i, TEXTO)
            ax.add_patch(plt.Circle((xc, yc), 0.42, fc="white", ec=cor, lw=2.2 if i in q.clientes else 1.3, zorder=2))
            ax.text(
                xc,
                yc + 0.08,
                c_(i),
                ha="center",
                va="center",
                fontsize=fs(12.5),
                fontweight="bold",
                color=cor,
                zorder=3,
            )
            ax.text(
                xc,
                yc - 0.22,
                f"d={inst.demandas[i]}",
                ha="center",
                va="center",
                fontsize=fs(8.5),
                color=TEXTO,
                zorder=3,
            )

        # facilidades
        for j in range(inst.J):
            xf, yf = _pos_facilidade(j, inst.J)
            aberta = y[j] == 1 or carga[j] > 1e-9
            cor = q.facilidades.get(j, AZUL if aberta else CINZA)
            ax.add_patch(
                FancyBboxPatch(
                    (xf - 1.25, yf - 0.5),
                    2.5,
                    1.0,
                    boxstyle="round,pad=0.04",
                    fc=FUNDO_FAC if aberta else "#f1f3f4",
                    ec=cor,
                    lw=2.4 if j in q.facilidades else 1.3,
                    ls="-" if aberta else "--",
                    zorder=2,
                )
            )
            ax.text(xf - 1.1, yf + 0.22, f_(j), fontsize=fs(13), fontweight="bold", color=cor, va="center", zorder=3)
            ax.text(
                xf + 1.15,
                yf + 0.22,
                f"f={inst.custos_fixos[j]}",
                fontsize=fs(10),
                color=TEXTO,
                va="center",
                ha="right",
                zorder=3,
            )
            # barra de capacidade
            cap = inst.capacidades[j]
            ax.add_patch(Rectangle((xf - 1.1, yf - 0.33), 2.2, 0.25, fc="white", ec=CINZA, lw=0.8, zorder=3))
            ax.add_patch(
                Rectangle(
                    (xf - 1.1, yf - 0.33),
                    2.2 * min(carga[j] / cap, 1),
                    0.25,
                    fc=cor if aberta else CINZA,
                    alpha=0.55,
                    lw=0,
                    zorder=3,
                )
            )
            ax.text(xf + 1.4, yf - 0.2, f"{carga[j]:.0f}/{cap}", fontsize=fs(10.5), va="center", color=TEXTO)
            if not aberta:
                ax.text(xf, yf - 0.62, "fechada", fontsize=fs(9), color=CINZA, ha="center", va="top")

        # fichas em movimento
        for xx, yy, rot, cor in fichas or []:
            ax.text(
                xx,
                yy,
                rot,
                fontsize=fs(11.5),
                fontweight="bold",
                color="white",
                ha="center",
                va="center",
                zorder=6,
                bbox=dict(boxstyle="round,pad=0.3", fc=cor, ec="none"),
            )

        # custo
        if mostrar_custo:
            fixo, transp, total = self.custo(np.rint(X).astype(np.int64), y)
            xc = xmax - 0.3
            ax.text(
                xc,
                8.55,
                f"custo = {fixo} + {transp} = {total}",
                fontsize=fs(15),
                ha="right",
                va="center",
                color=TEXTO,
                bbox=dict(boxstyle="round,pad=0.3", fc="#fef7e0", ec=LARANJA),
            )
            ax.text(
                xc,
                8.0 if not compacto else 7.95,
                "fixo + transporte",
                fontsize=fs(9.5),
                ha="right",
                va="center",
                color=CINZA,
            )

        # painel
        yy = q.painel_y
        for linha in [] if compacto else q.painel:
            ax.text(
                9.6,
                yy,
                linha.texto,
                fontsize=linha.tamanho,
                color=linha.cor,
                va="top",
                family="DejaVu Sans Mono" if linha.mono else "DejaVu Sans",
                fontweight="bold" if linha.negrito else "normal",
            )
            yy -= 0.42 * linha.tamanho / 12.5 + 0.06
        if callable(q.extra):
            q.extra(ax)

        fig.canvas.draw()
        largura, altura = fig.canvas.get_width_height()
        imagem = Image.frombuffer("RGBA", (largura, altura), fig.canvas.buffer_rgba()).convert("RGB")
        ESTADO["compacto"] = False
        return imagem


def transferencias(X0: NDArray[np.int64], X1: NDArray[np.int64]) -> list[tuple[int, int, int, int]]:
    """Decompõe a mudança ``X0 → X1`` em transferências ``(cliente, origem, destino, quantidade)``.

    Uma origem ``-1`` é carga nova (o cliente ainda não estava alocado, como no decodificador).
    """
    saida = []
    for i in range(X0.shape[0]):
        perdas = {j: int(X0[i, j] - X1[i, j]) for j in range(X0.shape[1]) if X0[i, j] > X1[i, j]}
        ganhos = {j: int(X1[i, j] - X0[i, j]) for j in range(X0.shape[1]) if X1[i, j] > X0[i, j]}
        for g, qg in ganhos.items():
            while qg > 0:
                origem = next((p for p, qp in perdas.items() if qp > 0), -1)
                q = qg if origem < 0 else min(qg, perdas[origem])
                if origem >= 0:
                    perdas[origem] -= q
                saida.append((i, origem, g, q))
                qg -= q
    return saida


class Filme:
    """Sequência de quadros com duração, salva como GIF + PNG e cortada em etapas (um clipe por etapa).

    Cada quadro parado fecha uma etapa, a menos que ``fim_de_etapa=False``; uma transição pertence à etapa do quadro
    parado que vem depois dela.
    """

    def __init__(self, des: Desenhista) -> None:
        self.des = des
        self.imagens: list[Image.Image] = []
        self.compactas: list[Image.Image] = []
        self.textos: list[dict[str, object] | None] = []
        self.duracoes: list[int] = []
        self.parado: list[bool] = []
        self.etapas: list[tuple[int, int]] = []  # [início, fim) de cada etapa em ``imagens``

    def quadro(
        self, X: NDArray[np.int64], y: NDArray[np.int64], q: Quadro, fim_de_etapa: bool = True, **kw: object
    ) -> None:
        self.imagens.append(self.des.render(X.astype(float), y, q, **kw))  # type: ignore[arg-type]
        self.compactas.append(self.des.render(X.astype(float), y, q, compacto=True, **kw))  # type: ignore[arg-type]
        linhas = q.painel if q.texto_etapa is None else q.texto_etapa
        self.textos.append(
            {
                "legenda": q.legenda,
                "layout": "w" if callable(q.extra) else "q",
                "linhas": [{"texto": l.texto, "cor": l.cor, "mono": l.mono, "negrito": l.negrito} for l in linhas],
            }
        )
        self.duracoes.append(q.duracao)
        self.parado.append(True)
        if fim_de_etapa:
            inicio = self.etapas[-1][1] if self.etapas else 0
            self.etapas.append((inicio, len(self.imagens)))

    def transicao(
        self, X0: NDArray[np.int64], X1: NDArray[np.int64], y0: NDArray[np.int64], q: Quadro, cor: str = LARANJA
    ) -> None:
        """Anima a passagem ``X0 → X1``: as arestas mudam de espessura e fichas levam a carga entre facilidades."""
        inst = self.des.inst
        movs = transferencias(X0, X1)
        for k in range(1, QUADROS_TRANSICAO + 1):
            t = k / QUADROS_TRANSICAO
            t = t * t * (3 - 2 * t)  # suavização
            Xt = X0 + (X1 - X0) * t
            fichas = []
            for i, a, b, qtd in movs:
                xb, yb = _pos_facilidade(b, inst.J)
                if a < 0:  # carga nova: sai do cliente
                    xa, ya = _pos_cliente(i, inst.I)
                    xa += 0.6
                    px, py = xa + (xb - 1.3 - xa) * t, ya + (yb - ya) * t
                else:
                    xa, ya = _pos_facilidade(a, inst.J)
                    xa += 1.3
                    xb += 1.3
                    ctrl = (max(xa, xb) + 1.6, (ya + yb) / 2)
                    px = (1 - t) ** 2 * xa + 2 * (1 - t) * t * ctrl[0] + t**2 * xb
                    py = (1 - t) ** 2 * ya + 2 * (1 - t) * t * ctrl[1] + t**2 * yb
                fichas.append((px, py, f"{c_(i)}:{qtd}", cor))
            y_t = np.maximum(y0, (X1.sum(axis=0) > 0).astype(np.int64))
            self.imagens.append(self.des.render(Xt, y_t, q, fichas=fichas, mostrar_custo=False, rotulos=False))
            self.compactas.append(
                self.des.render(Xt, y_t, q, fichas=fichas, mostrar_custo=False, rotulos=False, compacto=True)
            )
            self.textos.append(None)
            self.duracoes.append(MS_TRANSICAO)
            self.parado.append(False)

    def salvar(self, nome: str) -> None:
        SAIDA.mkdir(parents=True, exist_ok=True)
        quadros = [
            im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for im in self.imagens
        ]
        quadros[0].save(
            SAIDA / f"{nome}.gif",
            save_all=True,
            append_images=quadros[1:],
            duration=self.duracoes,
            loop=0,
            optimize=True,
        )
        self.imagens[0].save(SAIDA / f"{nome}_inicio.png")
        self.imagens[-1].save(SAIDA / f"{nome}.png")
        total = sum(self.duracoes) / 1000
        print(f"{nome}.gif: {len(self.imagens)} quadros, {total:.1f} s")
        self.salvar_etapas(nome)

    def salvar_etapas(self, nome: str) -> None:
        """Um clipe por etapa: começa no último quadro da etapa anterior e para no seu último quadro."""
        assert self.etapas and self.etapas[-1][1] == len(self.imagens), "há quadros depois da última etapa"
        pasta = SAIDA / "steps"
        pasta.mkdir(parents=True, exist_ok=True)
        for velho in pasta.glob(f"{nome}_*"):
            velho.unlink()
        resumo = []
        indice = []
        for k, (ini, fim) in enumerate(self.etapas, start=1):
            idx = list(range(ini, fim))
            texto = self.textos[fim - 1]
            assert texto is not None
            indice.append(
                {"etapa": k, "capa": f"{nome}_{k}.png", "clipe": f"{nome}_{k}.mp4" if len(idx) > 1 else None, **texto}
            )
            if len(idx) == 1:  # sem movimento: imagem parada
                self.compactas[idx[0]].save(pasta / f"{nome}_{k}.png")
                resumo.append("png")
                continue
            if ini > 0:  # emenda no quadro onde a etapa anterior parou
                idx = [ini - 1] + idx
            self.compactas[idx[0]].save(pasta / f"{nome}_{k}.png")
            ms = []
            for n, i in enumerate(idx):
                if n == len(idx) - 1:
                    ms.append(MS_FIM_DO_CLIPE)
                elif self.parado[i]:
                    ms.append(min(self.duracoes[i], MS_PAUSA_NO_CLIPE) if n > 0 else 400)
                else:
                    ms.append(self.duracoes[i])
            with imageio.get_writer(
                pasta / f"{nome}_{k}.mp4",
                fps=FPS_CLIPE,
                codec="libx264",
                quality=9,
                pixelformat="yuv420p",
                macro_block_size=16,
            ) as video:
                for i, d in zip(idx, ms, strict=True):
                    quadro = np.asarray(self.compactas[i])
                    for _ in range(max(1, round(d * FPS_CLIPE / 1000))):
                        video.append_data(quadro)
            resumo.append(f"{sum(ms) / 1000:.1f}s")
        (pasta / f"{nome}.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"  etapas ({len(self.etapas)}): " + ", ".join(resumo))


# ---------------------------------------------------------------------------------------------------------------------
# Texto dos movimentos
# ---------------------------------------------------------------------------------------------------------------------
def nome_movimento(m: Movimento) -> str:
    """Movimento na notação dos slides (base 1)."""
    if len(m) == 3:
        c, a, b = m
        return f"N1 ({c_(c)}, {f_(a)}→{f_(b)})"
    if len(m) == 4:
        c1, c2, a, b = m
        return f"N2 total ({c_(c1)}↔{c_(c2)}, {f_(a)}⇄{f_(b)})"
    c1, c2, a, b, q = m
    return f"N2 parcial ({c_(c1)}↔{c_(c2)}, {f_(a)}⇄{f_(b)}, q={q})"


def nome_curto(m: Movimento) -> str:
    """Forma curta para a lista tabu."""
    if len(m) == 3:
        return f"({c_(m[0])},{f_(m[1])},{f_(m[2])})"
    nomes = f"{c_(m[0])},{c_(m[1])},{f_(m[2])},{f_(m[3])}"
    return f"({nomes},q={m[4]})" if len(m) == 5 else f"({nomes})"


# ---------------------------------------------------------------------------------------------------------------------
# Figura da instância e GIF 0: a construção gulosa
# ---------------------------------------------------------------------------------------------------------------------
def figura_instancia(des: Desenhista) -> None:
    """A instância de brinquedo sem nenhuma alocação (figura compacta do slide do problema)."""
    inst = des.inst
    X = np.zeros((inst.I, inst.J))
    imagem = des.render(
        X, np.ones(inst.J, dtype=np.int64), Quadro("Instância de brinquedo"), mostrar_custo=False, compacto=True
    )
    (SAIDA / "steps").mkdir(parents=True, exist_ok=True)
    imagem.save(SAIDA / "steps" / "instancia.png")
    print("instancia.png")


def gif_gulosa(des: Desenhista) -> None:
    """A gulosa do enunciado, uma facilidade por vez; conferida com ``solucao_gulosa``."""
    inst = des.inst
    I, J = inst.I, inst.J
    C = inst.custos_transporte
    titulo = "Solução inicial gulosa: abre por f/s e atende os mais baratos"
    filme = Filme(des)
    ordem_f = np.argsort(inst.razao_custo_capacidade, kind="stable")
    ordem_c = np.argsort(C, axis=0, kind="stable")
    X = np.zeros((I, J), dtype=np.int64)
    y = np.zeros(J, dtype=np.int64)
    base = [
        Linha("Ordem de abertura (f/s crescente):", negrito=True),
        Linha(" < ".join(f"{f_(j)} {inst.razao_custo_capacidade[j]:.2f}" for j in ordem_f), mono=True),
    ]
    filme.quadro(
        X,
        y,
        Quadro(titulo, "Abre a facilidade de menor custo fixo por unidade de capacidade.", base, duracao=3500),
        mostrar_custo=False,
    )
    dem = inst.demandas.astype(np.int64).copy()
    livre = inst.capacidades.astype(np.int64).copy()
    atendidos: list[set[int]] = [set() for _ in range(J)]
    for j in ordem_f:
        if dem.sum() == 0:
            break
        j = int(j)
        y[j] = 1
        X0 = X.copy()
        linhas, bloqueios = [], []
        for c in ordem_c[:, j]:
            c = int(c)
            if livre[j] == 0:
                break
            if dem[c] == 0:
                continue
            rivais = inst.conflitos[c] & atendidos[j]
            if rivais:
                bloqueios.append((c, j))
                linhas.append(
                    Linha(
                        f"{c_(c)} (c={C[c, j]}): ✕ conflito com {', '.join(c_(o) for o in sorted(rivais))}",
                        mono=True,
                        cor=VERMELHO,
                    )
                )
                continue
            q = int(min(dem[c], livre[j]))
            dem[c] -= q
            livre[j] -= q
            atendidos[j].add(c)
            X[c, j] += q
            linhas.append(
                Linha(f"{c_(c)} (c={C[c, j]}): {q} un." + ("" if dem[c] == 0 else f", faltam {dem[c]}"), mono=True)
            )
        texto = (
            base
            + [
                Linha(
                    f"Abre {f_(j)} (capacidade {inst.capacidades[j]}), clientes por custo:", negrito=True, cor=LARANJA
                )
            ]
            + linhas
        )
        completa = dem.sum() == 0
        legenda = (
            f"{f_(j)} atende os clientes mais baratos para ela, sem conflito, até lotar."
            if not completa
            else "Toda a demanda atendida: para."
        )
        q_ = Quadro(
            titulo,
            legenda,
            texto,
            facilidades={j: LARANJA},
            bloqueios=bloqueios,
            arestas={(c, j): LARANJA for c in range(I) if X[c, j] > X0[c, j]},
            duracao=3500,
        )
        filme.transicao(X0, X.copy(), y, q_)
        if completa:
            q_.texto_etapa = texto + [Linha(f"custo final = {des.custo(X, y)[2]}", negrito=True, cor=VERDE)]
        filme.quadro(X, y, q_, mostrar_custo=completa)
    real = solucao_gulosa(inst)
    assert np.array_equal(real.X, X) and np.array_equal(real.y, y), "o passo a passo difere da gulosa real"
    filme.salvar("greedy")


# ---------------------------------------------------------------------------------------------------------------------
# GIF 1: N1
# ---------------------------------------------------------------------------------------------------------------------
def gif_ts_n1(des: Desenhista) -> None:
    inst = des.inst
    g = solucao_gulosa(inst)
    est = EstadoBusca(inst, g)
    viz = avaliar_vizinhanca(est, troca_flexivel=True)
    X, y = g.X.copy(), g.y.copy()
    livre = inst.capacidades - est.carga
    # o exemplo: realocação parcial de um cliente que tem uma facilidade aberta bloqueada por conflito
    escolha = None
    for k, (c, a, b) in enumerate(viz.n1):
        t = min(X[c, a], livre[b])
        bloq = [h for h in range(inst.J) if y[h] and livre[h] > 0 and est.bloqueio[c, h] > 0]
        if t < X[c, a] and bloq:
            escolha = (int(c), int(a), int(b), int(t), int(viz.delta[k]), bloq)
            break
    assert escolha is not None
    c, a, b, t, delta, bloq = escolha
    filme = Filme(des)
    titulo = "Busca Tabu · N1: realocação (c, f1 → f2)"
    filme.quadro(
        X,
        y,
        Quadro(
            titulo,
            "Solução gulosa: o ponto de partida da Busca Tabu.",
            [
                Linha("Movimento N1", negrito=True, tamanho=14),
                Linha("move carga do cliente c de f1 para f2"),
                Linha("t = min( X[c,f1] , livre(f2) )", mono=True),
                Linha(""),
                Linha("Válido se:", negrito=True),
                Linha("• f2 ≠ f1 e t > 0"),
                Linha("• f2 não atende ninguém em conflito com c"),
                Linha(""),
                Linha("Todo vizinho N1 é viável.", cor=VERDE),
            ],
            duracao=4200,
        ),
    )

    # candidatos do cliente c
    linhas = [Linha(f"Candidatos de {c_(c)} (em {f_(a)}: {X[c, a]})", negrito=True, tamanho=14)]
    for h in range(inst.J):
        if h == a:
            continue
        k = next((k for k, m in enumerate(viz.n1) if tuple(m) == (c, a, h)), None)
        if k is not None:
            th = min(X[c, a], livre[h])
            cor = VERDE if h == b else TEXTO
            linhas.append(
                Linha(
                    f"→ {f_(h)}: t = min({X[c, a]}, {livre[h]}) = {th}   Δ = {int(viz.delta[k]):+d}",
                    cor=cor,
                    mono=True,
                    tamanho=11.5,
                )
            )
        elif est.bloqueio[c, h] > 0:
            quem = ", ".join(c_(o) for o in inst.conflitos[c] if X[o, h] > 0)
            linhas.append(Linha(f"→ {f_(h)}: ✕ conflito com {quem}", cor=VERMELHO, mono=True, tamanho=11.5))
        else:
            linhas.append(Linha(f"→ {f_(h)}: ✕ sem capacidade livre", cor=VERMELHO, mono=True, tamanho=11.5))
    linhas += [
        Linha(""),
        Linha("Δ = t·(c[c,f2] − c[c,f1])", mono=True, tamanho=11.5),
        Linha("    + f(f2) se abre − f(f1) se esvazia", mono=True, tamanho=11.5),
    ]
    filme.quadro(
        X,
        y,
        Quadro(
            titulo,
            f"{c_(c)} conflita com quem {f_(bloq[0])} atende: essa porta está fechada.",
            linhas,
            clientes={c: LARANJA},
            facilidades={a: LARANJA, b: VERDE},
            arestas={(c, a): LARANJA},
            bloqueios=[(c, h) for h in bloq],
            duracao=5200,
        ),
    )

    X1 = X.copy()
    X1[c, a] -= t
    X1[c, b] += t
    y1 = (X1.sum(axis=0) > 0).astype(np.int64)
    q_mov = Quadro(
        titulo,
        f"Realocação parcial: só cabem {t} das {X[c, a]} unidades em {f_(b)}.",
        linhas,
        clientes={c: LARANJA},
        facilidades={a: LARANJA, b: VERDE},
    )
    filme.transicao(X, X1, y, q_mov)
    filme.quadro(
        X1,
        y1,
        Quadro(
            titulo,
            f"Vizinho gerado: {c_(c)} agora é atendido por duas facilidades (múltiplas fontes).",
            linhas
            + [
                Linha(""),
                Linha(
                    f"custo {des.custo(X, y)[2]} → {des.custo(X1, y1)[2]}  (Δ = {delta:+d})", negrito=True, cor=LARANJA
                ),
            ],
            clientes={c: LARANJA},
            arestas={(c, a): LARANJA, (c, b): VERDE},
            duracao=4500,
        ),
    )
    assert des.custo(X1, y1)[2] - des.custo(X, y)[2] == delta
    filme.salvar("ts_n1")


# ---------------------------------------------------------------------------------------------------------------------
# GIF 2: N2 (troca única)
# ---------------------------------------------------------------------------------------------------------------------
def gif_ts_n2(des: Desenhista) -> None:
    inst = des.inst
    g = solucao_gulosa(inst)
    est = EstadoBusca(inst, g)
    viz = avaliar_vizinhanca(est, troca_flexivel=True)
    X, y = g.X.copy(), g.y.copy()
    carga = est.carga
    C, cap = inst.custos_transporte, inst.capacidades
    off = len(viz.n1) + len(viz.n2)
    escolha = None
    for k, (c1, c2, a, b, q) in enumerate(viz.n22):
        qa, qb = X[c1, a], X[c2, b]
        estoura = carga[a] - qa + qb > cap[a] or carga[b] - qb + qa > cap[b]
        if estoura:
            escolha = (int(c1), int(c2), int(a), int(b), int(q), int(viz.delta[off + k]), int(qa), int(qb))
            break
    assert escolha is not None, "nenhuma troca parcial em que a total estoura"
    c1, c2, a, b, q, delta, qa, qb = escolha
    titulo = "Busca Tabu · N2: troca entre dois clientes"
    filme = Filme(des)
    base = [
        Linha("Movimento N2 (c1, c2, f1, f2)", negrito=True, tamanho=14),
        Linha("c1 passa carga de f1 → f2"),
        Linha("c2 passa carga de f2 → f1"),
        Linha(""),
        Linha("Total:   c1 manda tudo, c2 manda tudo"),
        Linha("Parcial: os dois mandam q = min(a, b)"),
        Linha("Fica a melhor das duas que for viável."),
    ]
    filme.quadro(
        X,
        y,
        Quadro(
            titulo,
            "Troca: as cargas das duas facilidades quase não mudam.",
            base,
            clientes={c1: LARANJA, c2: ROXO},
            arestas={(c1, a): LARANJA, (c2, b): ROXO},
            facilidades={a: TEXTO, b: TEXTO},
            duracao=4200,
        ),
    )
    nova_a, nova_b = carga[a] - qa + qb, carga[b] - qb + qa
    total = base + [
        Linha(""),
        Linha(f"Total: {c_(c1)} {f_(a)}→{f_(b)} ({qa}), {c_(c2)} {f_(b)}→{f_(a)} ({qb})", negrito=True, cor=VERMELHO),
        Linha(
            f"carga {f_(a)}: {carga[a]} − {qa} + {qb} = {nova_a} / {cap[a]}",
            mono=True,
            tamanho=11.5,
            cor=VERMELHO if nova_a > cap[a] else TEXTO,
        ),
        Linha(
            f"carga {f_(b)}: {carga[b]} − {qb} + {qa} = {nova_b} / {cap[b]}",
            mono=True,
            tamanho=11.5,
            cor=VERMELHO if nova_b > cap[b] else TEXTO,
        ),
        Linha("✕ estoura a capacidade: descartada", cor=VERMELHO, negrito=True),
    ]
    filme.quadro(
        X,
        y,
        Quadro(
            titulo,
            "A troca total não cabe.",
            total,
            clientes={c1: LARANJA, c2: ROXO},
            arestas={(c1, a): LARANJA, (c2, b): ROXO},
            facilidades={a: VERMELHO if nova_a > cap[a] else TEXTO, b: VERMELHO if nova_b > cap[b] else TEXTO},
            duracao=5200,
        ),
    )
    parcial = base + [
        Linha(""),
        Linha(f"Parcial: os dois trocam q = min({qa}, {qb}) = {q}", negrito=True, cor=VERDE),
        Linha(f"cargas de {f_(a)} e {f_(b)} não mudam", mono=True, tamanho=11.5),
        Linha(f"Δ = {q}·({C[c1, b]}−{C[c1, a]}) + {q}·({C[c2, a]}−{C[c2, b]}) = {delta:+d}", mono=True, tamanho=11.5),
    ]
    X1 = X.copy()
    X1[c1, a] -= q
    X1[c1, b] += q
    X1[c2, b] -= q
    X1[c2, a] += q
    q_mov = Quadro(
        titulo, "A troca parcial cabe: as duas fichas cruzam ao mesmo tempo.", parcial, clientes={c1: LARANJA, c2: ROXO}
    )
    filme.transicao(X, X1, y, q_mov)
    y1 = (X1.sum(axis=0) > 0).astype(np.int64)
    assert des.custo(X1, y1)[2] - des.custo(X, y)[2] == delta
    filme.quadro(
        X1,
        y1,
        Quadro(
            titulo,
            f"Vizinho {nome_movimento((c1, c2, a, b, q))}: Δ = {delta:+d}.",
            parcial,
            clientes={c1: LARANJA, c2: ROXO},
            arestas={(c1, b): LARANJA, (c2, a): ROXO, (c1, a): LARANJA, (c2, b): ROXO},
            duracao=4800,
        ),
    )
    filme.salvar("ts_n2")


# ---------------------------------------------------------------------------------------------------------------------
# GIF 3: iterações da Busca Tabu
# ---------------------------------------------------------------------------------------------------------------------
def gif_ts_tabu(des: Desenhista, iteracoes: int = 5) -> None:
    inst = des.inst
    est = EstadoBusca(inst, solucao_gulosa(inst))
    lista = ListaTabu(8)
    melhor = est.custo
    filme = Filme(des)
    titulo = "Busca Tabu · uma iteração = melhor vizinho não tabu"
    for it in range(1, iteracoes + 1):
        viz = avaliar_vizinhanca(est, troca_flexivel=True)
        ordem = primeiros_em_ordem(viz.delta, max(len(lista) + 1, 5))[:5]
        mov, delta = escolher_movimento(viz, est.custo, melhor, lista)
        linhas = [
            Linha(f"Iteração {it} · corrente {est.custo} · melhor {melhor}", negrito=True, tamanho=13.5),
            Linha(f"{len(viz.delta)} vizinhos; os 5 de menor custo:", tamanho=11.5),
        ]
        for k in ordem:
            m = viz.movimento(int(k))
            d = int(viz.delta[k])
            tabu = lista.eh_tabu(m)
            aspira = tabu and est.custo + d < melhor
            marca = "← escolhido" if m == mov else ("TABU" if tabu and not aspira else "")
            if aspira and m == mov:
                marca = "← tabu, mas aspira"
            cor = VERDE if m == mov else (VERMELHO if tabu else TEXTO)
            linhas.append(Linha(f"{d:+4d}  {nome_movimento(m)} {marca}", cor=cor, mono=True, tamanho=10.2))
        linhas += [Linha(""), Linha("Lista tabu (inversos):", negrito=True, tamanho=12)]
        linhas += [Linha("  " + nome_curto(m), mono=True, tamanho=10.5, cor=ROXO) for m in lista.itens[-4:]] or [
            Linha("  vazia", cor=CINZA, tamanho=11)
        ]
        pulou = lista.eh_tabu(viz.movimento(int(ordem[0]))) and viz.movimento(int(ordem[0])) != mov
        legenda = (
            "O melhor vizinho desfaz um passo recente: é tabu e não melhora o melhor global, então é pulado."
            if pulou
            else (
                "Aceita o melhor vizinho, mesmo que piore a corrente."
                if delta >= 0
                else "Aceita o melhor vizinho não tabu."
            )
        )
        X0, y0 = est.solucao.X.copy(), est.solucao.y.copy()
        envolvidos = {mov[0]: LARANJA} | ({mov[1]: ROXO} if len(mov) >= 4 else {})
        filme.quadro(
            X0, y0, Quadro(titulo, legenda, linhas, clientes=envolvidos, duracao=5600 if pulou else 4200, painel_y=7.9)
        )
        aplicar_movimento(est, mov, delta)
        lista.registrar(mov)
        melhor = min(melhor, est.custo)
        filme.transicao(X0, est.solucao.X.copy(), y0, Quadro(titulo, legenda, linhas, clientes=envolvidos))
        assert des.custo(est.solucao.X, est.solucao.y)[2] == est.custo
    filme.quadro(
        est.solucao.X,
        est.solucao.y,
        Quadro(
            titulo,
            "E assim até o prazo de J segundos; devolve a melhor solução vista.",
            [
                Linha("Regra de escolha", negrito=True, tamanho=14),
                Linha("1. ordena os vizinhos por Δ (estável)"),
                Linha("2. pega o 1º que não é tabu"),
                Linha("   ou que bate o melhor global (aspiração)"),
                Linha("3. aplica, mesmo se piorar"),
                Linha("4. o inverso entra na lista tabu"),
                Linha(""),
                Linha(f"melhor custo visto: {melhor}", negrito=True, cor=VERDE),
            ],
            duracao=4500,
        ),
    )
    filme.salvar("ts_tabu")


# ---------------------------------------------------------------------------------------------------------------------
# GIF 4: decodificador do PSO
# ---------------------------------------------------------------------------------------------------------------------
# Escolhidos por busca: a decodificação usa o reparo e um bloqueio por conflito, e a busca local sem fechamento não
# melhora a solução (166), enquanto com fechamento ela cai para 144.
POSICAO_EXEMPLO = np.array(
    [
        1.2,
        1.9,
        -0.9,
        -2.7,  # abertura F1..F4
        0.4,
        -2.1,
        1.3,
        -0.9,
        -0.3,
        2.9,
    ]
)  # prioridade c1..c6
SORTEIOS_EXEMPLO = np.array([0.67, 0.71, 0.53, 0.76])


class _Sorteios:
    """Gerador com sorteios fixos, para o decodificador real reproduzir o exemplo."""

    def __init__(self, valores: NDArray[np.float64]) -> None:
        self.valores = valores

    def random(self, n: int) -> NDArray[np.float64]:
        assert n == len(self.valores)
        return self.valores.copy()


def decodificar_passos(
    inst: Instance, x: NDArray[np.float64], r: NDArray[np.float64]
) -> tuple[NDArray[np.bool_], list[int], NDArray[np.int64], list[tuple[int, int, int, list[int]]], NDArray[np.int64]]:
    """O decodificador passo a passo (mesma lógica de ``decoder_kernel.alocar``).

    Returns:
        abertura sorteada, facilidades abertas pelo reparo, ordem dos clientes, alocações
        ``(cliente, facilidade, q, facilidades bloqueadas para o cliente)`` e a matriz X final.

    """
    J = inst.J
    aberta = sigmoide(x[:J]) > r
    sorteada = aberta.copy()
    reparo = []
    cap_aberta = inst.capacidades[aberta].sum()
    for j in np.argsort(inst.razao_custo_capacidade, kind="stable"):
        if cap_aberta >= inst.demandas.sum():
            break
        if not aberta[j]:
            aberta[j] = True
            cap_aberta += inst.capacidades[j]
            reparo.append(int(j))
    ordem = np.argsort(-x[J:], kind="stable")
    X = np.zeros((inst.I, J), dtype=np.int64)
    sobra = inst.capacidades.copy()
    bloqueado = np.zeros((inst.I, J), dtype=bool)
    passos = []
    for i in ordem:
        falta = inst.demandas[i]
        while falta > 0:
            ok = [j for j in range(J) if aberta[j] and sobra[j] > 0 and not bloqueado[i, j]]
            assert ok, "o exemplo não abre facilidade extra"
            j = min(ok, key=lambda j: inst.custos_transporte[i, j])
            q = int(min(falta, sobra[j]))
            passos.append((int(i), j, q, [h for h in range(J) if aberta[h] and bloqueado[i, h]]))
            X[i, j] += q
            falta -= q
            sobra[j] -= q
            for o in inst.conflitos[i]:
                bloqueado[o, j] = True
    return sorteada, reparo, ordem, passos, X


def gif_pso_decoder(des: Desenhista) -> Solucao:
    inst = des.inst
    x, r = POSICAO_EXEMPLO, SORTEIOS_EXEMPLO
    sorteada, reparo, ordem, passos, X_final = decodificar_passos(inst, x, r)
    real, aptidao = Decodificador(inst, Representacao(inst, usar_prioridade=True)).decodificar(x, _Sorteios(r))  # type: ignore[arg-type]
    assert np.array_equal(real.X, X_final), "o passo a passo difere do decodificador real"
    J = inst.J
    titulo = "PSO · decodificador: posição da partícula → solução (y, X)"
    filme = Filme(des)
    vazio = np.zeros((inst.I, J), dtype=np.int64)

    def barras(destaque: str) -> object:
        def desenhar(ax: Axes) -> None:
            caixa = (0.62, 0.12, 0.36, 0.66) if ESTADO["compacto"] else (0.6, 0.08, 0.38, 0.26)
            sub = ax.inset_axes(caixa, transform=ax.transAxes)
            sub.set_facecolor(FUNDO)
            cores = [AZUL if destaque in ("abre", "tudo") else CINZA] * J + [
                ROXO if destaque in ("prio", "tudo") else CINZA
            ] * inst.I
            sub.bar(range(J + inst.I), x, color=cores)
            sub.axhline(0, color=TEXTO, lw=0.8)
            sub.set_xticks(
                range(J + inst.I), [f_(j) for j in range(J)] + [c_(i) for i in range(inst.I)], fontsize=fs(9)
            )
            sub.tick_params(axis="y", labelsize=fs(8))
            sub.set_title("posição x  (J abertura + C prioridade)", fontsize=fs(10))
            for s in ("top", "right"):
                sub.spines[s].set_visible(False)

        return desenhar

    filme.quadro(
        vazio,
        np.zeros(J, dtype=np.int64),
        Quadro(
            titulo,
            "A partícula é um vetor de números reais; quem cria a solução é o decodificador.",
            [
                Linha("PSO-YP: x tem J + C posições", negrito=True, tamanho=14),
                Linha("• x[j]  → abrir a facilidade j?"),
                Linha("• x[J+i] → prioridade do cliente i"),
                Linha(""),
                Linha("PSO-Y: só as J primeiras;"),
                Linha("a ordem dos clientes é fixa (maior demanda)."),
            ],
            extra=barras("tudo"),
            duracao=4200,
        ),
        mostrar_custo=False,
    )

    linhas = [Linha("1. Abertura: abre j se sig(x[j]) > r", negrito=True, tamanho=13)]
    for j in range(J):
        s = sigmoide(x[j : j + 1])[0]
        linhas.append(
            Linha(
                f"{f_(j)}: sig({x[j]:+.1f}) = {s:.2f} {'>' if sorteada[j] else '≤'} r = {r[j]:.2f} → "
                f"{'abre' if sorteada[j] else 'fechada'}",
                mono=True,
                tamanho=10.5,
                cor=VERDE if sorteada[j] else CINZA,
            )
        )
    y_s = sorteada.astype(np.int64)
    filme.quadro(
        vazio,
        y_s,
        Quadro(
            titulo,
            "O sorteio dá diversidade: a mesma posição pode abrir facilidades diferentes.",
            linhas,
            extra=barras("abre"),
            duracao=5000,
        ),
        mostrar_custo=False,
    )

    cap_s = int(inst.capacidades[sorteada].sum())
    linhas2 = linhas + [
        Linha(""),
        Linha("2. Reparo de capacidade", negrito=True, tamanho=13),
        Linha(f"capacidade aberta {cap_s} < demanda {inst.demandas.sum()}", mono=True, tamanho=10.5, cor=VERMELHO),
    ]
    aberta = sorteada.copy()
    for n, j in enumerate(reparo):
        aberta[j] = True
        linhas2.append(
            Linha(
                f"+ abre {f_(j)} (menor f/s = {inst.razao_custo_capacidade[j]:.2f}) → "
                f"{int(inst.capacidades[aberta].sum())}",
                mono=True,
                tamanho=10.5,
                cor=AZUL,
            )
        )
        filme.quadro(
            vazio,
            aberta.astype(np.int64),
            Quadro(
                titulo,
                "Sem capacidade suficiente, abre na ordem da gulosa (f/s).",
                linhas2,
                facilidades={j: AZUL},
                extra=barras("abre"),
                duracao=3000,
            ),
            mostrar_custo=False,
            fim_de_etapa=n == len(reparo) - 1,
        )

    linhas3 = [
        Linha("3. Ordem: prioridade decrescente", negrito=True, tamanho=13),
        Linha("   " + " > ".join(c_(i) for i in ordem), mono=True, tamanho=11.5, cor=ROXO),
        Linha(""),
        Linha("4. Alocação gulosa", negrito=True, tamanho=13),
        Linha("cada cliente vai para a aberta mais barata", tamanho=11.5),
        Linha("com capacidade e sem conflito", tamanho=11.5),
    ]
    y_a = aberta.astype(np.int64)
    filme.quadro(
        vazio,
        y_a,
        Quadro(titulo, "A prioridade decide quem escolhe primeiro.", linhas3, extra=barras("prio"), duracao=3800),
        mostrar_custo=False,
    )
    X = vazio.copy()
    primeiro_bloqueio = next((n for n, p in enumerate(passos) if p[3]), len(passos))
    for n, (i, j, q, bloq) in enumerate(passos):
        X1 = X.copy()
        X1[i, j] += q
        txt = f"{c_(i)} → {f_(j)} (c={inst.custos_transporte[i, j]}), q={q}"
        if bloq:
            txt += f"; {', '.join(f_(h) for h in bloq)} bloqueada"
        lin = linhas3 + [Linha(""), Linha(txt, mono=True, tamanho=11, cor=LARANJA)]
        q_ = Quadro(
            titulo,
            "Conflito: depois que um cliente entra, seus rivais não podem usar aquela facilidade.",
            lin,
            clientes={i: LARANJA},
            bloqueios=[(i, h) for h in bloq],
            extra=barras("prio"),
        )
        filme.transicao(X, X1, y_a, q_)
        X = X1
        q_.duracao = 1900 if not bloq else 3400
        q_.arestas = {(i, j): LARANJA}
        # duas etapas de alocação: antes do primeiro bloqueio por conflito e dali até o fim
        filme.quadro(X, y_a, q_, mostrar_custo=False, fim_de_etapa=n in (primeiro_bloqueio - 1, len(passos) - 1))
    y_f = (X.sum(axis=0) > 0).astype(np.int64)
    fechadas = [f_(j) for j in range(J) if y_a[j] and not y_f[j]]
    final = [
        Linha("5. Limpeza e aptidão", negrito=True, tamanho=13),
        Linha(
            ("fecha as sem carga: " + ", ".join(fechadas)) if fechadas else "todas as abertas têm carga", tamanho=11.5
        ),
        Linha(""),
        Linha(f"aptidão = (demanda não atendida, custo)", mono=True, tamanho=11.5),
        Linha(f"        = {aptidao}", mono=True, tamanho=12, negrito=True, cor=VERDE),
        Linha(""),
        Linha("Toda solução completa vence", tamanho=11.5),
        Linha("qualquer solução incompleta.", tamanho=11.5),
    ]
    filme.quadro(
        X,
        y_f,
        Quadro(
            titulo,
            "Conferido: é exatamente o que o decodificador do código devolve.",
            final,
            duracao=5200,
            extra=barras("tudo"),
        ),
    )
    assert des.custo(X, y_f)[2] == aptidao[1]
    filme.salvar("pso_decoder")
    return real


# ---------------------------------------------------------------------------------------------------------------------
# GIF 5: busca local do PSO-YPL
# ---------------------------------------------------------------------------------------------------------------------
def gif_busca_local(des: Desenhista, partida: Solucao) -> None:
    inst = des.inst
    y = partida.y.astype(np.int64).copy()
    X = np.ascontiguousarray(partida.X, dtype=np.int64).copy()
    C = np.ascontiguousarray(inst.custos_transporte, dtype=np.int64)
    F = np.ascontiguousarray(inst.custos_fixos, dtype=np.int64)
    cap = np.ascontiguousarray(inst.capacidades, dtype=np.int64)
    conflito = np.ascontiguousarray(inst.matriz_conflitos)
    viz, n_viz = inst.vizinhos_conflito, inst.n_vizinhos_conflito
    carga, bloqueio, membros, n_membros, posicao = _estruturas_auxiliares(X, conflito, inst.J, inst.I)

    titulo = "PSO-YPL · busca local na solução do gbest"
    filme = Filme(des)
    regras = [
        Linha("Até 5 passadas; em cada uma:", negrito=True, tamanho=13.5),
        Linha("1. N1 de cada cliente"),
        Linha("2. trocas (total; se não, parcial)"),
        Linha("3. fechar cada facilidade aberta"),
        Linha("aplica na hora todo movimento que melhora", tamanho=11.5, cor=CINZA),
        Linha(""),
    ]
    sem_fechar = avaliacao(busca_local(partida, inst, fechamento=False), inst)
    filme.quadro(
        X,
        y,
        Quadro(
            titulo,
            f"Sem o fechamento, a busca local para em {sem_fechar}: N1 e trocas sozinhos não melhoram.",
            regras,
            duracao=4000,
        ),
    )
    historico: list[Linha] = []
    fechou = False
    for passada in range(1, 6):
        melhorou = False
        etapas: list[tuple[str, object]] = [(f"N1 de {c_(c)}", ("n1", c)) for c in range(inst.I)]
        etapas += [(f"trocas a partir de {f_(f)}", ("n2", f)) for f in range(inst.J)]
        etapas += [(f"fechar {f_(f)}", ("fecha", f)) for f in range(inst.J)]
        for rotulo, (tipo, k) in etapas:  # type: ignore[misc]
            X0, y0, custo0 = X.copy(), y.copy(), des.custo(X, y)[2]
            if tipo == "n1":
                ok = realocar_cliente(k, y, X, C, F, cap, carga, bloqueio, membros, n_membros, posicao, viz, n_viz)
            elif tipo == "n2":
                ok = trocar_a_partir_de(
                    k, X, C, cap, carga, bloqueio, conflito, membros, n_membros, posicao, viz, n_viz
                )
            else:
                ok = fechar_facilidade(k, y, X, C, F, cap, carga, bloqueio, membros, n_membros, posicao, viz, n_viz)
            if not ok:
                continue
            melhorou = True
            y[:] = (X.sum(axis=0) > 0).astype(np.int64)
            custo1 = des.custo(X, y)[2]
            assert custo1 < custo0
            fechou |= tipo == "fecha"
            historico.append(
                Linha(
                    f"passada {passada}: {rotulo:<22} {custo0} → {custo1}",
                    mono=True,
                    tamanho=10.5,
                    cor=VERDE if tipo == "fecha" else LARANJA,
                )
            )
            cor = VERDE if tipo == "fecha" else LARANJA
            legenda = {
                "n1": "N1: realocar carga do cliente para uma facilidade mais barata.",
                "n2": "Troca: dois clientes trocam de facilidade.",
                "fecha": f"Fechamento: toda a carga de {f_(k)} cabe nas outras abertas, e o custo fixo some.",
            }[tipo]
            q_ = Quadro(
                titulo,
                legenda,
                regras + historico[-7:],
                facilidades={k: cor} if tipo != "n1" else {},
                clientes={k: cor} if tipo == "n1" else {},
            )
            filme.transicao(X0, X.copy(), y0, q_, cor=cor)
            q_.duracao = 3400
            filme.quadro(X, y, q_)
        if not melhorou:
            historico.append(Linha(f"passada {passada}: nenhuma melhora → fim", mono=True, tamanho=10.5, cor=CINZA))
            break
    assert fechou, "o exemplo deveria fechar uma facilidade"
    real = busca_local(partida, inst, fechamento=True)
    assert np.array_equal(real.X, X), "o passo a passo difere da busca local real"
    filme.quadro(
        X,
        y,
        Quadro(
            titulo, "Conferido com busca_local(..., fechamento=True) do código.", regras + historico[-7:], duracao=5200
        ),
    )
    filme.salvar("ypl_local_search")


# ---------------------------------------------------------------------------------------------------------------------
# GIF 6: path relinking
# ---------------------------------------------------------------------------------------------------------------------
def _elite_da_busca_tabu(inst: Instance, iteracoes: int = 40) -> ListaElite:
    """Elite como no G-TS-n2flex-pr: a gulosa e cada solução que melhora o melhor custo da busca."""
    est = EstadoBusca(inst, solucao_gulosa(inst))
    elite = ListaElite(20)
    elite.oferecer(est.solucao.copia(), est.custo)
    lista = ListaTabu(8)
    melhor = est.custo
    for _ in range(iteracoes):
        viz = avaliar_vizinhanca(est, troca_flexivel=True)
        if len(viz.delta) == 0:
            break
        mov, delta = escolher_movimento(viz, est.custo, melhor, lista)
        aplicar_movimento(est, mov, delta)
        lista.registrar(mov)
        if est.custo < melhor:
            melhor = est.custo
            elite.oferecer(est.solucao.copia(), est.custo)
    return elite


def gif_path_relinking(des: Desenhista) -> None:
    inst = des.inst
    elite = _elite_da_busca_tabu(inst)
    k_ini, k_guia = elite.escolher_inicial_e_guia()
    assert k_guia is not None
    inicial = elite.solucao(k_ini)
    inicial.fechar_vazias()
    guia = elite.solucao(k_guia).X
    est = EstadoBusca(inst, inicial)
    custos = [est.custo]
    distancias = [int(np.abs(est.solucao.X - guia).sum())]
    titulo = "Path relinking · da melhor solução da elite até a guia"
    filme = Filme(des)

    def grades(X: NDArray[np.int64], passo: str) -> object:
        def desenhar(ax: Axes) -> None:
            compacto = ESTADO["compacto"]
            # célula (largura, altura), origem das grades e distância entre elas
            cw, ch, gx, gy, sep = (0.66, 0.5, 9.6, 7.0, 3.45) if compacto else (0.55, 0.42, 9.7, 6.2, 3.0)
            for col, (M, nome) in enumerate([(X, "corrente"), (guia, "guia")]):
                x0, y0 = gx + col * sep, gy
                ax.text(x0 + 2 * cw, y0 + 0.5, nome, ha="center", fontsize=fs(11.5), fontweight="bold")
                for j in range(inst.J):
                    ax.text(x0 + 0.3 + j * cw, y0 + 0.12, f_(j), ha="center", fontsize=fs(8.5), color=CINZA)
                for i in range(inst.I):
                    ax.text(
                        x0 - 0.12, y0 - 0.25 - i * ch, c_(i), ha="right", va="center", fontsize=fs(8.5), color=CINZA
                    )
                    for j in range(inst.J):
                        v, gv = X[i, j], guia[i, j]
                        cor = "#fce8e6" if (col == 0 and v > gv) else ("#e6f4ea" if (col == 0 and v < gv) else "white")
                        ax.add_patch(
                            Rectangle(
                                (x0 + 0.05 + j * cw, y0 - (ch + 0.04) - i * ch),
                                cw - 0.05,
                                ch - 0.04,
                                fc=cor,
                                ec=CINZA,
                                lw=0.6,
                            )
                        )
                        ax.text(
                            x0 + 0.3 + j * cw,
                            y0 - 0.26 - i * ch,
                            str(M[i, j]) if M[i, j] else "·",
                            ha="center",
                            va="center",
                            fontsize=fs(9.5),
                        )
            ax.text(gx, gy - 6 * ch - 0.32, "vermelho: acima da guia · verde: abaixo", fontsize=fs(9.5), color=CINZA)
            caixa = (0.62, 0.06, 0.36, 0.26) if compacto else (0.61, 0.1, 0.36, 0.22)
            sub = ax.inset_axes(caixa, transform=ax.transAxes)
            sub.set_facecolor(FUNDO)
            sub.plot(range(len(custos)), custos, "-o", color=AZUL, ms=4)
            sub.axhline(custos[0], color=CINZA, ls="--", lw=0.8)
            k = int(np.argmin(custos))
            sub.plot([k], [custos[k]], "o", color=VERDE, ms=9, mfc="none", mew=2)
            sub.set_title(f"custo ao longo do caminho · distância à guia {distancias[-1]}", fontsize=fs(9.5))
            sub.tick_params(labelsize=fs(8))
            sub.set_xlim(-0.3, max(len(custos), 4) - 0.7)
            sub.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
            for s in ("top", "right"):
                sub.spines[s].set_visible(False)
            if not compacto:
                ax.text(9.7, 7.85, passo, fontsize=12, fontweight="bold", color=LARANJA)

        return desenhar

    filme.quadro(
        est.solucao.X,
        est.solucao.y,
        Quadro(
            titulo,
            f"Elite com {len(elite)} soluções da busca; a inicial é a de menor custo e a guia a mais distante dela.",
            extra=grades(est.solucao.X, f"início: distância Σ|X − guia| = {distancias[0]}"),
            duracao=5000,
            texto_etapa=[
                Linha(
                    f"inicial: custo {custos[0]} · guia: custo {avaliacao(elite.solucao(k_guia), inst)}", negrito=True
                ),
                Linha(f"distância Σ|X − guia| = {distancias[0]}", mono=True),
            ],
        ),
    )
    melhor = est.custo
    while True:
        pares = pares_direcionais(est.solucao.X, guia)
        if pares is None:
            break
        n1 = melhor_n1(est, pares)
        n2, _ = melhor_n2(est, pares, None)
        passo = n1 if n2 is None or (n1 is not None and n1.delta <= n2.delta) else n2
        if passo is None:
            break
        X0, y0 = est.solucao.X.copy(), est.solucao.y.copy()
        _aplicar(est, passo)
        custos.append(est.custo)
        distancias.append(int(np.abs(est.solucao.X - guia).sum()))
        tipo = "N1_R" if len(passo.transferencias) == 1 else "N2_R"
        desc = "; ".join(f"{c_(c)} {f_(a)}→{f_(b)} ({q})" for c, a, b, q in passo.transferencias)
        texto = f"passo {len(custos) - 1}: {tipo} {desc}  Δ={passo.delta:+d}"
        q_ = Quadro(
            titulo,
            "Cada passo tira carga de onde a corrente está acima da guia e põe onde está abaixo; "
            "pega o vizinho mais barato, mesmo que piore.",
            extra=grades(X0, texto),
        )
        filme.transicao(X0, est.solucao.X.copy(), y0, q_)
        assert des.custo(est.solucao.X, est.solucao.y)[2] == est.custo
        filme.quadro(
            est.solucao.X,
            est.solucao.y,
            Quadro(
                titulo,
                q_.legenda,
                extra=grades(est.solucao.X, texto),
                duracao=3000,
                texto_etapa=[
                    Linha(f"passo {len(custos) - 1}: {tipo}", negrito=True, cor=LARANJA),
                    Linha(desc, mono=True),
                    Linha(f"custo {custos[-2]} → {custos[-1]} (Δ = {passo.delta:+d})", mono=True),
                    Linha(f"distância à guia: {distancias[-1]}", mono=True),
                ],
            ),
        )
        melhor = min(melhor, est.custo)
    assert np.array_equal(est.solucao.X, guia) or len(custos) > 1
    k = int(np.argmin(custos))
    fim = f"Chegou à guia em {len(custos) - 1} passos. A melhor solução do caminho " + (
        f"é a do passo {k} (custo {custos[k]} < {custos[0]})." if k > 0 else "é a própria inicial: aqui não melhorou."
    )
    filme.quadro(
        est.solucao.X,
        est.solucao.y,
        Quadro(
            titulo,
            fim,
            extra=grades(est.solucao.X, "fim do caminho"),
            duracao=5500,
            texto_etapa=[
                Linha("custos no caminho: " + " → ".join(map(str, custos)), mono=True),
                Linha(f"melhor: {min(custos)}", negrito=True, cor=VERDE),
            ],
        ),
    )
    filme.salvar("path_relinking")


def main() -> None:
    """Gera as seis GIFs."""
    des = Desenhista(instancia())
    figura_instancia(des)
    gif_gulosa(des)
    gif_ts_n1(des)
    gif_ts_n2(des)
    gif_ts_tabu(des)
    gbest = gif_pso_decoder(des)
    gif_busca_local(des, gbest)
    gif_path_relinking(des)


if __name__ == "__main__":
    main()
