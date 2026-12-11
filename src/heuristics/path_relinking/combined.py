"""Path relinking sobre a elite de várias etapas de busca (variantes ``pr_mix`` e ``pr_pso``).

Cada etapa é uma busca (Busca Tabu ou PSO) com parte do prazo ``J``; todas oferecem as suas melhorias à mesma lista
elite. Ao fim do prazo, o path relinking final (até ``J/10`` segundos a mais) caminha entre soluções que vieram de
configurações diferentes, o que dá mais diversidade à elite do que uma única Busca Tabu determinística.
"""

from dataclasses import replace

from src.domain.instance import Instance
from src.domain.result import Melhoria, ResultadoBusca
from src.heuristics.path_relinking.after_search import relinking_final
from src.heuristics.path_relinking.elite import ListaElite


def relinking_das_etapas(
    inst: Instance, elite: ListaElite, etapas: list[ResultadoBusca], tempo_limite: float
) -> ResultadoBusca:
    """Junta o resultado das etapas e roda o path relinking final sobre a elite compartilhada.

    Args:
        inst: instância.
        elite: elite que as etapas alimentaram.
        etapas: resultados das etapas, na ordem em que rodaram (uma depois da outra).
        tempo_limite: prazo ``J`` total das etapas (o path relinking recebe ``J/10``).

    Returns:
        O resultado da melhor etapa, com custo e solução do path relinking se ele melhorou. ``extras`` ganha
        ``etapas`` (custo e tempo de cada uma) e ``path_relinking`` (mesmo formato das variantes ``pr``).

    """
    inicios, acumulado = [], 0.0
    for etapa in etapas:
        inicios.append(acumulado)
        acumulado += etapa.tempo_total
    melhor = min(range(len(etapas)), key=lambda k: etapas[k].custo)
    base = etapas[melhor]
    solucao, custo, info = relinking_final(inst, elite, base.solucao, base.custo, tempo_limite)
    info = info | {"tempo_mh": acumulado}
    melhorias = [Melhoria(m.iteracao, m.tempo + inicios[melhor], m.custo) for m in base.melhorias]
    tempo_total = acumulado + info["tempo"]
    tempo_ate_melhor = base.tempo_ate_melhor + inicios[melhor]
    if custo < base.custo:
        melhorias.append(Melhoria(base.iteracoes, tempo_total, custo))
        tempo_ate_melhor = tempo_total
    return replace(
        base,
        solucao=solucao,
        custo=custo,
        nao_atendida=solucao.demanda_nao_atendida(inst),
        iteracoes=sum(e.iteracoes for e in etapas),
        tempo_total=tempo_total,
        tempo_ate_melhor=tempo_ate_melhor,
        melhorias=melhorias,
        historico=[],
        extras=base.extras
        | {
            "etapas": [{"custo": e.custo, "tempo": e.tempo_total, "iteracoes": e.iteracoes} for e in etapas],
            "etapa_vencedora": melhor,
            "path_relinking": info,
        },
    )
