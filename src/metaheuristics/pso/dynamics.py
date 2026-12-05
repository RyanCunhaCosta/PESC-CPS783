r"""Dinâmica do PSO: inércia, velocidade e posição.

Equações (slide 13 do tema 10, com a inércia de Shi e Eberhart, 1998):

    v_k \leftarrow w\,v_k + c_1 r_1 \odot (p_k - x_k) + c_2 r_2 \odot (g - x_k),
    \qquad |v_{kd}| \le v_{\max}

    x_k \leftarrow x_k + v_k, \qquad |x_{kd}| \le x_{\lim}

em que $p_k$ é o pbest da partícula, $g$ o gbest e
$r_1, r_2 \sim U(0, 1)^D$ são sorteados por componente a cada atualização.

- O termo $w v_k$ (inércia) mantém a direção atual: $w$ alto favorece
  a exploração, $w$ baixo o refinamento. Aqui $w$ cai linearmente de
  $w_{ini}$ a $w_{fim}$ ao longo do orçamento (tempo ou iterações), no perfil escolhido em ``forma_inercia``
  (linear, exponencial, quadrática ou adaptativa).
- $c_1 r_1 (p_k - x_k)$ é o componente cognitivo (experiência própria);
  $c_2 r_2 (g - x_k)$ é o social (experiência do enxame). $c_1$ e $c_2$ podem variar linearmente no tempo
  (``c1_final`` e ``c2_final``).
- $v_{\max}$ evita passos grandes demais; $x_{\lim}$ evita que a sigmoide
  sature, o que tornaria a decisão de abertura praticamente fixa.
"""

import numpy as np
from numpy.typing import NDArray

from src.metaheuristics.pso.parameters import ParametrosPSO

TAXA_EXPONENCIAL = 3.0
"""Taxa da inércia exponencial: com ``3``, a inércia percorre 95% da queda na primeira metade do orçamento."""


def inercia(p: ParametrosPSO, fracao_decorrida: float, taxa_sucesso: float = 0.0) -> float:
    r"""Inércia no instante dado, conforme ``p.forma_inercia``.

    Com $f$ a fração do orçamento já usada ($0 \le f \le 1$):

    - ``lin``: $w = w_i + (w_f - w_i) f$;
    - ``quad``: $w = w_i + (w_f - w_i) f^2$ (cai devagar no início e rápido no fim);
    - ``exp``: $w = w_f + (w_i - w_f)\,(e^{-k f} - e^{-k}) / (1 - e^{-k})$, com $k = 3$ (cai rápido no início);
    - ``adapt``: $w = (w_{max} - w_{min})\,P_s + w_{min}$, em que $P_s$ é a fração de partículas que melhoraram o
      pbest na última iteração (Nickabadi et al., citado em Jakubcová et al., 2014). $w_{max}$ e $w_{min}$ são o
      maior e o menor entre ``w_inicial`` e ``w_final``.

    Args:
        p: parâmetros.
        fracao_decorrida: fração do orçamento já usada, entre 0 e 1.
        taxa_sucesso: fração de partículas que melhoraram o pbest na última iteração (só a forma ``adapt`` usa).

    Raises:
        ValueError: se a forma de inércia for desconhecida.

    """
    wi, wf = p.w_inicial, p.w_final
    if p.forma_inercia == "lin":
        return wi + (wf - wi) * fracao_decorrida
    if p.forma_inercia == "quad":
        return wi + (wf - wi) * fracao_decorrida**2
    if p.forma_inercia == "exp":
        k = TAXA_EXPONENCIAL
        decaimento = (np.exp(-k * fracao_decorrida) - np.exp(-k)) / (1.0 - np.exp(-k))
        return float(wf + (wi - wf) * decaimento)
    if p.forma_inercia == "adapt":
        return (max(wi, wf) - min(wi, wf)) * taxa_sucesso + min(wi, wf)
    raise ValueError(f"Forma de inércia desconhecida: {p.forma_inercia}")


def coeficientes(p: ParametrosPSO, fracao_decorrida: float) -> tuple[float, float]:
    """``(c1, c2)`` no instante dado: variam linearmente de ``c1`` a ``c1_final`` e de ``c2`` a ``c2_final``."""
    c1 = p.c1 + (p.c1_final - p.c1) * fracao_decorrida
    c2 = p.c2 + (p.c2_final - p.c2) * fracao_decorrida
    return c1, c2


def mover_particula(
    x: NDArray[np.float64],
    v: NDArray[np.float64],
    pbest: NDArray[np.float64],
    gbest: NDArray[np.float64],
    w: float,
    c1: float,
    c2: float,
    p: ParametrosPSO,
    rng: np.random.Generator,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Aplica as equações de velocidade e posição a uma partícula.

    Args:
        x: posição atual.
        v: velocidade atual.
        pbest: melhor posição da partícula.
        gbest: melhor posição do enxame.
        w: inércia.
        c1: peso cognitivo.
        c2: peso social.
        p: parâmetros (``vmax``, ``xlim``).
        rng: gerador de $r_1$ e $r_2$.

    Returns:
        Nova posição e nova velocidade.

    """
    r1, r2 = rng.random(len(x)), rng.random(len(x))
    v_nova = np.clip(w * v + c1 * r1 * (pbest - x) + c2 * r2 * (gbest - x), -p.vmax, p.vmax)
    x_nova = np.clip(x + v_nova, -p.xlim, p.xlim)
    return x_nova, v_nova
