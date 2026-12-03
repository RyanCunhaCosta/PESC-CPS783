# Como contribuir: novas heurísticas e metaheurísticas

Este guia mostra, com exemplos, onde mexer para criar cada tipo de variação. A ideia geral do código é:

- **um arquivo, uma responsabilidade**: cada movimento, construtiva ou parte de uma metaheurística tem o seu
  arquivo, que abre com uma docstring explicando o método (o que faz, por que, de onde veio a ideia, custo);
- **type hints em todas as funções** e docstrings no formato `Args:` / `Returns:`;
- **resultados reproduzíveis**: toda aleatoriedade vem de um `np.random.Generator` criado a partir da semente
  da rodada; nunca use `random` ou `np.random.<função>` direto;
- **soluções sempre viáveis**: construtivas e movimentos não geram soluções que violem capacidade ou conflito
  (o verificador em `src/evaluation/solution/feasibility.py` confere no fim de cada rodada).

Antes de começar, rode `uv run pytest` para confirmar que está tudo passando (ver o passo a passo no
[README](README.md#como-rodar-passo-a-passo)).

## Mapa rápido

| Quero criar... | Onde | Precisa registrar em |
|---|---|---|
| uma variante do PSO (outros parâmetros) | `src/metaheuristics/pso/variants.py` | nada além disso |
| uma configuração da Busca Tabu | `src/evaluation/experiments/catalog.py` | `METAHEURISTICAS` e `executar_metaheuristica` |
| uma heurística construtiva | `src/heuristics/constructive/<nome>.py` | na metaheurística que vai usá-la |
| um movimento de vizinhança | `src/heuristics/neighborhoods/<nome>.py` | `neighborhood.py` (TS) ou busca local |
| uma metaheurística nova | `src/metaheuristics/<nome>/` | `catalog.py` |

Tudo o que é registrado no catálogo passa a funcionar em `cflp-rodar --mh <SIGLA>` e aparece na tabela.

## 1. Nova variante do PSO

As variantes são combinações de parâmetros de `ParametrosPSO` (`src/metaheuristics/pso/parameters.py`, onde
cada parâmetro está documentado). Para criar uma, acrescente uma entrada em `VARIANTES_PSO`:

```python
# src/metaheuristics/pso/variants.py
VARIANTES_PSO: dict[str, ParametrosPSO] = {
    "PSO-Y": ParametrosPSO(usar_prioridade=False, busca_local=False),
    "PSO-P": ParametrosPSO(usar_prioridade=True, busca_local=False),
    "PSO-H": ParametrosPSO(usar_prioridade=True, busca_local=True),
    "PSO-H50": ParametrosPSO(usar_prioridade=True, busca_local=True, n_particulas=50),  # nova
}
```

Pronto: `uv run cflp-rodar --mh PSO-H50 --instancias I_50 --sementes 2 --fator-tempo 0.1` já funciona.
Atualize também a tabela da docstring de `variants.py`, explicando o que a variante testa.

## 2. Nova configuração da Busca Tabu

A TS não tem um dicionário de variantes; as configurações são casos em `catalog.py`. Exemplo de uma TS com lista
tabu de tamanho 16:

```python
# src/evaluation/experiments/catalog.py
METAHEURISTICAS: list[str] = ["TS", "TS-16"] + list(VARIANTES_PSO)


def executar_ts(inst: Instance, semente: int, tempo_limite: float | None,
                tamanho_lista_tabu: int = 8) -> ResultadoBusca:
    inicial = solucao_aleatoria_viavel(inst, np.random.default_rng(semente))
    if tempo_limite is None:
        return busca_tabu(inst, inicial, tamanho_lista_tabu=tamanho_lista_tabu)
    return busca_tabu(inst, inicial, tamanho_lista_tabu=tamanho_lista_tabu,
                      max_iter=None, max_iter_sem_melhoria=None, tempo_limite=tempo_limite)


def executar_metaheuristica(sigla, inst, semente, tempo_limite=None):
    if sigla == "TS":
        return executar_ts(inst, semente, tempo_limite)
    if sigla == "TS-16":
        return executar_ts(inst, semente, tempo_limite, tamanho_lista_tabu=16)
    ...
```

Os parâmetros disponíveis estão na assinatura de `busca_tabu` (`src/metaheuristics/tabu_search/algorithm.py`).
Com limite de tempo, desligue sempre os limites de iterações, como acima: a parada do trabalho é só por tempo.

## 3. Nova heurística construtiva

Uma construtiva recebe a instância (e, se for aleatória, um gerador) e devolve uma `Solucao`. A forma mais
simples é reaproveitar o esquema comum de `allocation.py` (abrir facilidades numa ordem e, em cada uma, atender
clientes numa ordem), mudando só as ordens. Exemplo: abrir primeiro as facilidades de maior capacidade.

```python
# src/heuristics/constructive/largest_capacity.py
"""Construtiva que abre primeiro as facilidades de maior capacidade.

(explique aqui a ideia, por que ela pode ser boa e quais as limitações)
"""

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.allocation import construir_por_ordem


def solucao_maior_capacidade(inst: Instance) -> Solucao:
    """Abre facilidades da maior para a menor capacidade; clientes do mais barato ao mais caro."""
    ordem_facilidades = np.argsort(-inst.capacidades, kind="stable").tolist()
    ordem_por_custo = np.argsort(inst.custos_transporte, axis=0, kind="stable")

    def clientes_mais_baratos_primeiro(j: int) -> list[int]:
        return ordem_por_custo[:, j].tolist()

    solucao, falta = construir_por_ordem(inst, ordem_facilidades, clientes_mais_baratos_primeiro)
    if falta > 0:
        raise RuntimeError(f"{falta} unidades de demanda sem atendimento")
    solucao.fechar_vazias()
    return solucao
```

Regras:

- use `kind="stable"` nas ordenações, para os empates não dependerem da plataforma;
- se for aleatória, receba `rng: np.random.Generator` e use só ele (veja `randomized.py`);
- garanta que toda a demanda é atendida, ou trate o caso em que não é (sortear de novo, avisar, abortar).

Para usá-la, troque a construtiva na metaheurística: na TS, em `executar_ts` (`catalog.py`); no PSO, em
`pso` (`src/metaheuristics/pso/algorithm.py`, linha da `solucao_gulosa`). Lembre que isso muda o BIni da tabela.
Acrescente um teste em `tests/test_constructive.py` que confira que a solução é viável (`eh_viavel`).

## 4. Novo movimento de vizinhança

Cada movimento é um arquivo em `src/heuristics/neighborhoods/` com três partes, como `relocation.py` (N1) e
`swap.py` (N2):

1. **fórmula do delta**: a variação de custo do movimento, calculada só com as posições que mudam;
2. **avaliação**: `avaliar_<movimento>(estado) -> (movimentos, deltas)`, que devolve todos os movimentos válidos
   da solução corrente (uma linha por movimento, em ordem fixa) e os seus deltas. Use as estruturas de
   `EstadoBusca` (`state.py`): `estado.carga[j]` e `estado.bloqueio[i, j]` (o cliente `i` só pode ir para `j` se
   `bloqueio[i, j] == 0`);
3. **aplicação**: `aplicar_<movimento>(estado, ...)`, que altera a solução usando `estado.transferir(cliente,
   origem, destino, quantidade)`, que já atualiza `X`, cargas e bloqueios. Ajuste `y` (abrir/fechar) se o
   movimento mudar quais facilidades atendem alguém. O custo **não** é alterado aqui: quem aplica soma o delta.

Só gere movimentos que mantêm a solução viável (capacidade e conflitos); assim a busca nunca precisa de
penalidade.

Para a **Busca Tabu** usar o movimento, inclua-o em `avaliar_vizinhanca` e `aplicar_movimento`
(`neighborhood.py`) e defina o movimento inverso em `moves.py` (é ele que entra na lista tabu). Isso muda os
resultados da TS; se a ideia for comparar, crie uma nova sigla no catálogo em vez de alterar a TS atual.

Para a **busca local do PSO-H** (`src/heuristics/local_search/`), a lógica fica no núcleo compilado com numba
(`first_improvement_kernel.py`): escreva o movimento como laços simples sobre arrays NumPy (sem objetos Python,
dicionários ou conjuntos) e decore com `@numba.njit(cache=True)`.

Teste obrigatório: aplique alguns movimentos e confira que `estado.custo == avaliacao(estado.solucao, inst)` e
que `eh_viavel(estado.solucao, inst)` continua verdadeiro (veja `tests/test_neighborhoods.py`).

## 5. Nova metaheurística

Crie uma pasta `src/metaheuristics/<nome>/` com um arquivo por parte (por exemplo `parameters.py`,
`operators.py`, `algorithm.py`), seguindo `tabu_search/` e `pso/`. A função principal deve:

- receber a instância, a semente (ou uma solução inicial) e `tempo_limite: float | None`;
- usar `CriterioParada` (`src/metaheuristics/stopping.py`) para parar, conferindo o tempo a cada iteração;
- registrar cada melhora da melhor solução como `Melhoria(iteracao, tempo, custo)` (curva de convergência);
- devolver um `ResultadoBusca` (`src/domain/result.py`) com `custo_inicial` = custo da construtiva (BIni) e
  `tempo_ate_melhor` = tempo da última melhora.

Esqueleto:

```python
# src/metaheuristics/<nome>/algorithm.py
import time

import numpy as np

from src.domain.instance import Instance
from src.domain.result import Melhoria, ResultadoBusca
from src.evaluation.solution.objective import avaliacao
from src.heuristics.constructive.greedy import solucao_gulosa
from src.metaheuristics.stopping import CriterioParada


def minha_mh(inst: Instance, semente: int = 0, tempo_limite: float | None = None,
             max_iter: int | None = 300) -> ResultadoBusca:
    """(explique o método)"""
    parada = CriterioParada(max_iter=max_iter, tempo_limite=tempo_limite)
    inicio = time.perf_counter()
    rng = np.random.default_rng(semente)
    melhor = solucao_gulosa(inst)
    melhor_custo = custo_inicial = avaliacao(melhor, inst)
    melhorias = [Melhoria(0, 0.0, melhor_custo)]
    iteracao = 0
    while True:
        motivo = parada.motivo_parada(iteracao, 0, time.perf_counter() - inicio)
        if motivo is not None:
            break
        iteracao += 1
        # ... gerar uma nova solução viável com rng, calcular o custo e, se melhorar:
        #     melhor, melhor_custo = nova, custo_novo
        #     melhorias.append(Melhoria(iteracao, time.perf_counter() - inicio, melhor_custo))
    return ResultadoBusca(
        solucao=melhor, custo=melhor_custo, custo_inicial=custo_inicial,
        nao_atendida=melhor.demanda_nao_atendida(inst), iteracoes=iteracao,
        tempo_total=time.perf_counter() - inicio, tempo_ate_melhor=melhorias[-1].tempo,
        melhorias=melhorias, extras={"parada": motivo},
    )
```

Depois registre no catálogo (`src/evaluation/experiments/catalog.py`): acrescente a sigla em
`METAHEURISTICAS` e um caso em `executar_metaheuristica` que chame `minha_mh(inst, semente,
tempo_limite)`, desligando os limites de iterações quando houver `tempo_limite`. Acrescente testes em
`tests/test_metaheuristics.py` (por exemplo: na toy, a solução é viável e o custo é ≤ BIni).

## Antes de terminar

- [ ] `uv run pytest` passa;
- [ ] `uv run ruff check src tests` e `uv run mypy` sem erros;
- [ ] o arquivo novo abre com uma docstring que explica o método;
- [ ] um teste rápido roda: `uv run cflp-rodar --mh <SIGLA> --instancias I_50 --sementes 2 --fator-tempo 0.1`;
- [ ] se mudou uma MH que já tem rodadas gravadas, use uma sigla nova (ou apague as rodadas antigas dela em
      `data/outputs/runs/<SIGLA>/`), para a tabela não misturar versões;
- [ ] nas comparações, rode todas as MHs com o mesmo `--processos`;
- [ ] se a mudança afeta o que o notebook mostra, reexecute `notebooks/trabalho.ipynb`.
