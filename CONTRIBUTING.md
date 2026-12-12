# Como contribuir: novas heurísticas e metaheurísticas

Este guia mostra, com exemplos, onde mexer para criar cada tipo de variação. A ideia geral do código é:

- **um arquivo, uma responsabilidade**: cada movimento, construtiva ou parte de uma metaheurística tem o seu
  arquivo, que abre com uma docstring explicando o método (o que faz, por que, de onde veio a ideia, custo);
- **type hints em todas as funções** e docstrings no formato `Args:` / `Returns:`;
- **resultados reproduzíveis**: toda aleatoriedade vem de um `np.random.Generator` criado a partir da semente
  da rodada; nunca use `random` ou `np.random.<função>` direto;
- **soluções sempre viáveis**: construtivas e movimentos não geram soluções que violem capacidade ou conflito
  (o verificador em `src/domain/feasibility.py` confere no fim de cada rodada).

Antes de começar, rode `uv run pytest` para confirmar que está tudo passando (ver o passo a passo no
[README](README.md#como-rodar-passo-a-passo)).

## Mapa rápido

| Quero criar... | Onde | Precisa registrar em |
|---|---|---|
| uma variante do PSO ou da Busca Tabu (outros parâmetros, outra construtiva) | `src/experiments/variants/<nome_canonico>.py` (copie `src/experiments/variants/_modelo.py`) | nada: o catálogo descobre o arquivo |
| uma heurística construtiva | `src/heuristics/constructive/<nome>.py` | `constructive/__init__.py` e o `CONSTRUTIVA` de um arquivo de `src/experiments/variants/` |
| um movimento de vizinhança | `src/heuristics/neighborhoods/<nome>.py` | `neighborhood.py` (TS) ou busca local |
| uma metaheurística nova | `src/metaheuristics/<nome>/` | um arquivo em `src/experiments/variants/` |

Tudo o que está em `src/experiments/variants/` passa a funcionar em `cflp-run --variants <NOME>` e aparece na tabela.

Comandos úteis para trabalhar com as variantes:

```powershell
uv run cflp-run --list                  # nome, status, hipótese e baseline de cada variante
uv run cflp-run --hypothesis H9 --instances I_50 --seeds 2 --time-factor 0.1   # variantes da hipótese e baselines
uv run cflp-diff G-PSO-YP-w_9to4_lin G-PSO-YPL-w_9to4_lin                 # o que muda entre duas configurações
uv run cflp-variants                       # regenera experiments/index.md (rode depois de criar ou editar uma variante)
```

## 1. Nova variante do PSO

Cada variante é **um arquivo em `src/experiments/variants/`**. O nome do arquivo é o nome canônico da taxonomia
(`experiments/taxonomy.md`) em minúsculas, com `-` trocado por `_` (por exemplo,
`src/experiments/variants/g_pso_ypl_w_9to4_lin.py`). O arquivo segue sempre o mesmo molde:

1. docstring com `Hipótese`, `Baseline`, `Diferença`, `Autor` e as seções `Nocional`, `Objetivo` e `Referências`;
2. `NOME`: o nome canônico;
3. `CONSTRUTIVA`: `gulosa` ou `aleatoria` (`src/heuristics/constructive`), ambas com a assinatura `(inst, semente)`;
4. `PARAMETROS`: `ParametrosPSO(...)` com **todos** os campos (não há valores padrão;
   `src/metaheuristics/pso/parameters.py` documenta cada um);
5. `executar(inst, semente, tempo_limite)`, que só junta as peças.

Passos: copie `src/experiments/variants/_modelo.py` para o novo nome, preencha o docstring e os parâmetros, e rode

```powershell
uv run cflp-run --variants <NOME> --instances I_50 --seeds 2 --time-factor 0.1
```

O catálogo (`src/experiments/catalog.py`) descobre o arquivo sozinho. Os testes de
`tests/test_experiments.py` conferem o molde: o arquivo bate com o nome, o nome segue a taxonomia, os parâmetros
são do tipo certo e coerentes com o nome, a parada é só por tempo e o docstring está completo.

**Variante só planejada.** Crie o arquivo com o docstring (mais `Status`, `Configuração prevista` e `Pendente`),
`NOME` e `IMPLEMENTADO = False`, sem `CONSTRUTIVA`, `PARAMETROS` nem `executar`. Ela aparece em `PLANEJADOS` no
catálogo e não roda. Para implementá-la, declare o molde completo e apague `IMPLEMENTADO = False`.

Os exemplos prontos são `src/experiments/variants/g_pso_y_w_9to4_lin.py`, `g_pso_yp_w_9to4_lin.py` e
`g_pso_ypl_w_9to4_lin.py` (a ablação Y, YP, YPL). Se a variação for um parâmetro ou componente novo (um perfil de
inércia, um extra como `close`), defina antes o token na taxonomia e acrescente o campo em `ParametrosPSO`.

## 2. Nova configuração da Busca Tabu

Mesmo molde, com `ParametrosTS(tamanho_lista_tabu, max_iter, max_iter_sem_melhoria)` em `PARAMETROS` e
`busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)` em `executar`. Os exemplos são
`src/experiments/variants/g_ts.py` (início guloso) e `src/experiments/variants/r_ts.py` (início aleatório). A parada dos experimentos é só por
tempo: deixe `max_iter` e `max_iter_sem_melhoria` em `None`.

Para testes e comparações com o notebook, `busca_tabu_de_solucao(inst, solucao_inicial, parametros)` parte de uma
solução já pronta e aceita limites de iterações.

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

Para usá-la nos experimentos, ofereça também a forma `(inst, semente) -> Solucao` (como `gulosa` e `aleatoria`),
exporte em `src/heuristics/constructive/__init__.py` e use no `CONSTRUTIVA` de um arquivo de `src/experiments/variants/`.
Lembre que isso muda o BIni da tabela.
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
from src.domain.objective import avaliacao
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

Depois crie um arquivo em `src/experiments/variants/` (a partir de `_modelo.py`) cujo `executar(inst, semente, tempo_limite)`
chame `minha_mh(inst, semente, tempo_limite)`, com os limites de iterações desligados. Acrescente testes em
`tests/test_metaheuristics.py` (por exemplo: na toy, a solução é viável e o custo é ≤ BIni).

## Antes de terminar

- [ ] `uv run pytest` passa;
- [ ] `uv run ruff check src tests experiments` e `uv run mypy` sem erros;
- [ ] o arquivo novo abre com uma docstring que explica o método;
- [ ] um teste rápido roda: `uv run cflp-run --variants <NOME> --instances I_50 --seeds 2 --time-factor 0.1`;
- [ ] se mudou uma MH que já tem rodadas gravadas, use um nome novo (outro arquivo em `src/experiments/variants/`, ou apague as rodadas antigas dele em
      `data/outputs/runs/<NOME>/`), para a tabela não misturar versões;
- [ ] nas comparações, rode todas as MHs com o mesmo `--processes`;
- [ ] se a mudança afeta o que o notebook mostra, reexecute `notebooks/assignment.ipynb`.
