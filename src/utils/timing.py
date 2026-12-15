"""Conferência de prazo durante uma busca.

As rodadas param por tempo. Partes demoradas que rodam dentro do laço de uma
metaheurística (como a busca local do PSO-YPL) recebem o instante em que precisam
parar, medido com ``time.perf_counter()``, e consultam esta função entre um passo e
outro.
"""

import time


def passou_do_prazo(prazo: float | None) -> bool:
    """``True`` se ``prazo`` (instante de ``time.perf_counter``) já passou; ``None`` = sem prazo."""
    return prazo is not None and time.perf_counter() >= prazo
