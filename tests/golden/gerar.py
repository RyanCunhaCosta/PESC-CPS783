"""Regrava ``tests/golden/referencia.json`` com o resultado atual de todas as variantes (ver ``golden.py``)."""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from golden import casos, chave, rodar  # noqa: E402

DESTINO = Path(__file__).with_name("referencia.json")


def main() -> None:
    referencia = {}
    inicio = time.perf_counter()
    for caso in casos():
        referencia[chave(*caso)] = rodar(*caso)
        print(f"{time.perf_counter() - inicio:7.1f}s  {chave(*caso)}", flush=True)
    DESTINO.write_text(json.dumps(referencia, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(referencia)} casos gravados em {DESTINO}")


if __name__ == "__main__":
    main()
