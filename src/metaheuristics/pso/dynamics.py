r"""Dinâmica do PSO: inércia, velocidade e posição.

Equações (slide 13 do tema 10, com a inércia de Shi e Eberhart, 1998):

    v_k \leftarrow w\,v_k + c_1 r_1 \odot (p_k - x_k) + c_2 r_2 \odot (g - x_k),
    \qquad |v_{kd}| \le v_{\max}

    x_k \leftarrow x_k + v_k, \qquad |x_{kd}| \le x_{\lim}

em que $p_k$ é o pbest da partícula, $g$ o gbest e
$r_1, r_2 \sim U(0, 1)^D$ são sorteados por componente a cada atualização.

- O termo $w v_k$ (inércia) mantém a direção atual: $w$ alto favorece
  a exploração, $w$ baixo o refinamento. Aqui $w$ cai linearmente de
  $w_{ini}$ a $w_{fim}$ ao longo do orçamento (tempo ou iterações).
- $c_1 r_1 (p_k - x_k)$ é o componente cognitivo (experiência própria);
  $c_2 r_2 (g - x_k)$ é o social (experiência do enxame).
- $v_{\max}$ evita passos grandes demais; $x_{\lim}$ evita que a sigmoide
  sature, o que tornaria a decisão de abertura praticamente fixa.
"""

import numpy as np
from numpy.typing import NDArray

from src.metaheuristics.pso.parameters import ParametrosPSO


def inercia(p: ParametrosPSO, fracao_decorrida: float) -> float:
    """Inércia linear: ``w_inicial`` no início e ``w_final`` ao fim do orçamento.

    Args:
        p: parâmetros.
        fracao_decorrida: fração do orçamento já usada, entre 0 e 1.

    """
    return p.w_inicial + (p.w_final - p.w_inicial) * fracao_decorrida


def mover_particula(
    x: NDArray[np.float64],
    v: NDArray[np.float64],
    pbest: NDArray[np.float64],
    gbest: NDArray[np.float64],
    w: float,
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
        p: parâmetros (``c1``, ``c2``, ``vmax``, ``xlim``).
        rng: gerador de $r_1$ e $r_2$.

    Returns:
        Nova posição e nova velocidade.

    """
    r1, r2 = rng.random(len(x)), rng.random(len(x))
    v_nova = np.clip(w * v + p.c1 * r1 * (pbest - x) + p.c2 * r2 * (gbest - x), -p.vmax, p.vmax)
    x_nova = np.clip(x + v_nova, -p.xlim, p.xlim)
    return x_nova, v_nova
