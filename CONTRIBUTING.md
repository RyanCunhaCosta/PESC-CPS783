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
uv run cflp-variants --list             # nome, hipótese e baseline de cada variante
uv run cflp-run --hypothesis H9 --instances I_50 --seeds 2 --time-factor 0.1   # variantes da hipótese e baselines
uv run cflp-diff G-PSO-YP-w_9to4_lin G-PSO-YPL-w_9to4_lin                 # o que muda entre duas configurações
uv run cflp-variants                       # regenera docs/experiments/index.md (rode depois de criar ou editar uma variante)
```

## 1. Nova variante do PSO

Cada variante é **um arquivo em `src/experiments/variants/`**. O nome do arquivo é o nome canônico da taxonomia
(`docs/experiments/taxonomy.md`) em minúsculas, com `-` trocado por `_` (por exemplo,
`src/experiments/variants/g_pso_ypl_w_9to4_lin.py`). O arquivo segue sempre o mesmo molde:

1. docstring com `Hipótese`, `Baseline`, `Diferença`, `Autor` e as seções `Nocional`, `Objetivo` e `Referências`
   (uma linha `Chave: valor` longa continua nas linhas seguintes, com recuo);
2. `NOME`: o nome canônico;
3. `CONSTRUTIVA`: `gulosa`, `gulosa_desempate`, `demanda` ou `aleatoria` (`src/heuristics/constructive`), todas com
   a assinatura `(inst, semente)`;
4. `PARAMETROS`: derivado do baseline com `dataclasses.replace`, importando o módulo do baseline como `baseline`.
   Por exemplo, a variante com busca local no gbest é

   ```python
   from src.experiments.variants import g_pso_yp_w_9to4_lin as baseline
   from src.metaheuristics.pso.parameters import BuscaLocalGbest

   PARAMETROS = replace(baseline.PARAMETROS, busca_local=BuscaLocalGbest(passadas=5, fechamento=False))
   ```

   `ParametrosPSO` tem os campos sempre presentes (`n_particulas`, `max_iter`, `max_sem_melhoria`) e os grupos
   `dinamica` (inércia, coeficientes, `vmax`, `xlim`) e `codificacao` (prioridade, ordem fixa, PSO binário). Os
   recursos opcionais são grupos que valem `None` quando desligados: `busca_local`, `reinicio`, `relink` (no
   vetor de abertura) e `path_relinking` (nas alocações). `src/metaheuristics/pso/parameters.py` documenta cada
   campo e recusa combinações sem sentido ao construir. Só as raízes (`g_pso_y_w_9to4_lin.py` e `g_ts.py`)
   declaram a configuração inteira;
5. `executar(inst, semente, tempo_limite)` e `PROTOCOLO` só quando a variante tem protocolo próprio (prazo
   diferente, como `*_t110`, ou etapas combinadas, como `pr_mix` e `pr_pso`). Sem eles, o catálogo roda a
   metaheurística do tipo de `PARAMETROS` com a `CONSTRUTIVA`.

Passos: copie `src/experiments/variants/_modelo.py` para o novo nome, preencha o docstring e os parâmetros, e rode

```powershell
uv run cflp-run --variants <NOME> --instances I_50 --seeds 2 --time-factor 0.1
```

O catálogo (`src/experiments/catalog.py`) descobre o arquivo sozinho. Os testes de `tests/test_variants.py`
conferem o molde: o arquivo bate com o nome, o nome segue a taxonomia, o baseline importado é o do docstring, os
parâmetros são do tipo certo e coerentes com o nome, a parada é só por tempo e o docstring está completo. Depois,
rode `uv run cflp-variants` para regenerar `docs/experiments/index.md` (um teste confere que ele está atualizado).

Os exemplos prontos são `src/experiments/variants/g_pso_y_w_9to4_lin.py`, `g_pso_yp_w_9to4_lin.py` e
`g_pso_ypl_w_9to4_lin.py` (a ablação Y, YP, YPL). Se a variação for um parâmetro ou componente novo (um perfil de
inércia, um extra como `close`), defina antes o token na taxonomia e acrescente o campo no grupo certo de
`ParametrosPSO` (um recurso novo vira um grupo opcional e uma extensão em `src/metaheuristics/pso/extensions.py`).

## 2. Nova configuração da Busca Tabu

Mesmo molde, com `ParametrosTS` em `PARAMETROS`: o tamanho da lista tabu (`tamanho_lista_tabu` fixo ou
`divisor_lista_tabu`, que dá `(J + C) / divisor`; exatamente um dos dois), os limites `max_iter` e
`max_iter_sem_melhoria`, as vizinhanças extras `vizinhanca_n22` e `troca_flexivel` (não as duas juntas) e os
grupos opcionais `relink` e `path_relinking`. O catálogo roda `busca_tabu(inst, PARAMETROS, CONSTRUTIVA,
semente, tempo_limite)`. Os exemplos são `src/experiments/variants/g_ts.py` (início guloso) e `r_ts.py` (início
aleatório). A parada dos experimentos é só por tempo: deixe `max_iter` e `max_iter_sem_melhoria` em `None`.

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

Para usá-la nos experimentos, ofereça também a forma `(inst, semente) -> Solucao` (como `gulosa`,
`gulosa_desempate`, `demanda` e `aleatoria`; as três primeiras ficam em `greedy.py`, sobre o mesmo
`_construir_gulosa`), exporte em `src/heuristics/constructive/__init__.py`, defina a letra da construtiva na
taxonomia e use no `CONSTRUTIVA` de um arquivo de `src/experiments/variants/`.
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
penalidade. Movimentos entre pares de entradas `(cliente, facilidade)`, como as trocas, reaproveitam `_blocks.py`:
o laço por blocos, as regras de conflito da troca total e da parcial e a ordenação final dos movimentos.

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

Depois crie um arquivo em `src/experiments/variants/` (a partir de `_modelo.py`) cujo `executar(inst, semente,
tempo_limite)` chame `minha_mh(inst, semente, tempo_limite)`, com os limites de iterações desligados (ou ensine
`executar_modulo`, em `catalog.py`, a reconhecer os parâmetros dela). Acrescente testes em
`tests/test_<nome>.py` (por exemplo: na toy, a solução é viável e o custo é ≤ BIni). O pacote novo fica na
camada `metaheuristics` e só importa `domain`, `utils` e `heuristics` (`tests/test_layers.py` confere).

## Antes de terminar

- [ ] `uv run pytest` e `uv run pytest -m slow` passam (o segundo inclui a referência das 40 variantes em
      `tests/golden/`; se a mudança altera resultados de propósito, regenere-a com
      `uv run python tests/golden/gerar.py` e explique no commit);
- [ ] `uv run ruff check src tests` e `uv run mypy` sem erros;
- [ ] o arquivo novo abre com uma docstring que explica o método;
- [ ] um teste rápido roda: `uv run cflp-run --variants <NOME> --instances I_50 --seeds 2 --time-factor 0.1`;
- [ ] se mudou uma variante que já tem rodadas gravadas, use um nome novo (outro arquivo em
      `src/experiments/variants/`) ou apague as rodadas antigas dela em `data/outputs/runs/<NOME>/`, para a tabela
      não misturar versões (um teste lento confere que os parâmetros gravados batem com os das variantes);
- [ ] nas comparações, rode todas as variantes com o mesmo `--processes`;
- [ ] se a mudança afeta o que o notebook mostra, reexecute `notebooks/assignment.ipynb`.
