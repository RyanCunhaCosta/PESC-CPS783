"""Migra os registros de rodada (``data/outputs/runs``) para o formato 2.

Formato 1 (até a v1.0): chave ``mh`` com o nome da variante e ``parametros`` plano, como ``asdict`` do
``ParametrosPSO``/``ParametrosTS`` antigos (27 e 12 campos; registros antigos não têm os campos acrescentados
depois, que valem o padrão que tinham: ``path_relinking=False``, ``pr_elite=20``, ``pr_guia="distante"``,
``pr_periodico=0`` e ``divisor_lista_tabu=None``).

Formato 2: chave ``variante`` e ``parametros`` agrupado como os parâmetros atuais (``dinamica``, ``codificacao`` e os
recursos opcionais ``busca_local``, ``reinicio``, ``relink`` e ``path_relinking``, que valem ``None`` quando
desligados), mais ``versao_registro: 2``. Os campos de um recurso desligado (por exemplo ``reinicio_fracao`` sem
reinício) não têm efeito e não são levados.

A migração é idempotente: registros que já estão no formato 2 ficam como estão. Uso::

    uv run python tools/migrate_run_records.py            # migra data/outputs/runs
    uv run python tools/migrate_run_records.py --conferir  # só diz quantos faltam
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
VERSAO = 2

_PADROES_V1 = {"path_relinking": False, "pr_elite": 20, "pr_guia": "distante", "pr_periodico": 0}


def _path_relinking(p: dict[str, Any]) -> dict[str, Any] | None:
    if not p["path_relinking"]:
        return None
    return {"elite": p["pr_elite"], "guia": p["pr_guia"], "periodicos": p["pr_periodico"]}


def _relink(p: dict[str, Any]) -> dict[str, Any] | None:
    if p["relink_periodo"] is None:
        return None
    return {"periodo": p["relink_periodo"], "elites": p["relink_elites"], "pontos": p["relink_pontos"]}


_CAMPOS_DINAMICA = ("w_inicial", "w_final", "forma_inercia", "c1", "c1_final", "c2", "c2_final", "vmax", "xlim")


def aninhar_pso(plano: dict[str, Any]) -> dict[str, Any]:
    """``parametros`` de um PSO no formato 1 → formato 2."""
    p = _PADROES_V1 | plano
    return {
        "n_particulas": p["n_particulas"],
        "max_iter": p["max_iter"],
        "max_sem_melhoria": p["max_sem_melhoria"],
        "dinamica": {k: p[k] for k in _CAMPOS_DINAMICA},
        "codificacao": {k: p[k] for k in ("usar_prioridade", "ordem_fixa", "abertura_por_velocidade")},
        "busca_local": (
            {"passadas": p["passadas_busca_local"], "fechamento": p["fechamento_na_busca_local"]}
            if p["busca_local"]
            else None
        ),
        "reinicio": (
            {"limite": p["reinicio_limite"], "fracao": p["reinicio_fracao"]}
            if p["reinicio_limite"] is not None
            else None
        ),
        "relink": _relink(p),
        "path_relinking": _path_relinking(p),
    }


def aninhar_ts(plano: dict[str, Any]) -> dict[str, Any]:
    """``parametros`` de uma Busca Tabu no formato 1 → formato 2."""
    p = _PADROES_V1 | {"divisor_lista_tabu": None} | plano
    return {
        "tamanho_lista_tabu": p["tamanho_lista_tabu"],
        "divisor_lista_tabu": p["divisor_lista_tabu"],
        "max_iter": p["max_iter"],
        "max_iter_sem_melhoria": p["max_iter_sem_melhoria"],
        "vizinhanca_n22": p["vizinhanca_n22"],
        "troca_flexivel": p["troca_flexivel"],
        "relink": _relink(p),
        "path_relinking": _path_relinking(p),
    }


def aninhar(plano: dict[str, Any]) -> dict[str, Any]:
    """Converte ``parametros`` do formato 1, reconhecendo o algoritmo pelos campos."""
    return aninhar_pso(plano) if "n_particulas" in plano else aninhar_ts(plano)


def migrar_registro(dados: dict[str, Any]) -> dict[str, Any]:
    """Um registro no formato 1 → formato 2 (a ordem das chaves é a do ``RegistroRodada`` novo)."""
    if dados.get("versao_registro") == VERSAO:
        return dados
    novo: dict[str, Any] = {}
    for chave, valor in dados.items():
        if chave == "mh":
            novo["variante"] = valor
        elif chave == "parametros":
            novo["parametros"] = aninhar(valor)
        else:
            novo[chave] = valor
    novo["versao_registro"] = VERSAO
    return novo


def main() -> None:
    """Migra (ou só confere) todos os registros da pasta."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pasta", type=Path, default=RAIZ / "data" / "outputs" / "runs")
    parser.add_argument("--conferir", action="store_true", help="não grava; só conta os registros no formato 1")
    args = parser.parse_args()
    arquivos = sorted(args.pasta.glob("*/*/seed_*.json"))
    pendentes = 0
    for arquivo in arquivos:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        if dados.get("versao_registro") == VERSAO:
            continue
        pendentes += 1
        if not args.conferir:
            arquivo.write_text(json.dumps(migrar_registro(dados), ensure_ascii=False), encoding="utf-8")
    acao = "no formato 1" if args.conferir else "migrados"
    print(f"{pendentes} de {len(arquivos)} registros {acao}")
    if args.conferir and pendentes:
        sys.exit(1)


if __name__ == "__main__":
    main()
