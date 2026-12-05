# CPS783: Busca Tabu e PSO para o CFLP com conflitos

Trabalho computacional da disciplina **CPS783 – Metaheurísticas em Otimização Combinatória**
(PESC/COPPE/UFRJ, 2026/3, profa. Laura). Grupo: Renan Barbosa e Ryan Costa.

O problema é o de localização de facilidades capacitadas com múltiplas fontes e pares de clientes
conflitantes: decidir quais facilidades abrir e quanto cada uma envia a cada cliente, atendendo toda a
demanda, respeitando as capacidades e sem que uma facilidade atenda dois clientes em conflito, com o menor
custo fixo mais custo de transporte. O enunciado completo está em
[`docs/moodle/assignment/statement.md`](docs/moodle/assignment/statement.md) e os critérios de avaliação em
[`docs/moodle/assignment/grading_criteria.md`](docs/moodle/assignment/grading_criteria.md).

Metaheurísticas implementadas:

Cada variante é um arquivo em [`experiments/variants/`](experiments/variants/), nomeado pela taxonomia em
[`experiments/taxonomy.md`](experiments/taxonomy.md) (`<construtiva>-<algoritmo>[-<estrutura>-<inércia>][-extras]`, em que a
construtiva é `G` gulosa ou `R` aleatória).

| Nome | Tipo | Descrição |
|---|---|---|
| `G-TS` | ponto a ponto | Busca Tabu com as vizinhanças N1 (realocação) e N2 (troca), avaliação por delta vetorizada, partindo da gulosa |
| `R-TS` | ponto a ponto | a mesma Busca Tabu, partindo de uma solução aleatória viável sorteada com a semente |
| `G-PSO-Y-w_9to4_lin` | populacional | PSO com partícula só de abertura `y`; clientes em ordem fixa por demanda |
| `G-PSO-YP-w_9to4_lin` | populacional | PSO com abertura `y` e prioridade dos clientes |
| `G-PSO-YPL-w_9to4_lin` | populacional | PSO-YP com busca local no gbest (PSO híbrido) |

Nos textos e no notebook, as três variantes do PSO aparecem também como PSO-Y, PSO-P e PSO-H.

A lista completa, com as variantes planejadas, hipóteses e baselines, está em [`experiments/index.md`](experiments/index.md) (gerada por `uv run cflp-variants`).

Para entender o código, comece pelo notebook [`notebooks/assignment.ipynb`](notebooks/assignment.ipynb), que
explica cada parte e roda tudo na instância de exemplo.

## Estrutura

```
├── src/                                código (pacote Python `src`), uma pasta por papel
│   ├── domain/                         o que o problema é: instance (classe da professora), solution (y, X),
│   │                                   result (resultado de uma rodada)
│   ├── heuristics/
│   │   ├── constructive/               allocation (esquema comum), greedy (gulosa), randomized (aleatória)
│   │   ├── neighborhoods/              moves, state e um arquivo por movimento: relocation (N1),
│   │   │                               swap (N2), partial_swap; neighborhood junta N1 e N2
│   │   └── local_search/               busca local de primeira melhora (PSO-H) e seu núcleo numba
│   ├── metaheuristics/
│   │   ├── stopping.py                 critério de parada
│   │   ├── tabu_search/                tabu_list, selection (aspiração), algorithm (laço)
│   │   └── pso/                        parameters, representation, decoder (+ núcleo numba),
│   │                                   dynamics, swarm, incumbent (melhor da rodada),
│   │                                   algorithm (laço e hibridização)
│   ├── evaluation/
│   │   ├── solution/                   avaliar uma solução: objective, feasibility, milp (ótimo da toy)
│   │   └── campaign/                   protocolo do trabalho: catalog (carrega experiments/), runner (uma rodada),
│   │                                   run_records (JSON), summary_table (BIni/Best/Gap...), variants, cli
│   └── utils/                          paths (pastas de dados e instâncias), instance_reader, timing (prazo)
├── experiments/                        documentação e variantes testadas
│   ├── variantes/                      um arquivo .py por variante (construtiva, parâmetros, executar) e _modelo.py
│   └── *.md                            taxonomia, hipóteses, experimentos, plano, diagrama e índice gerado
├── tests/                              testes automatizados (pytest)
├── notebooks/
│   ├── assignment.ipynb                  apresentação do trabalho na toy
│   └── history/                      notebooks originais (Busca Tabu v1 e v2, PSO), só como registro
├── data/
│   ├── inputs/                         instâncias: I_50 a I_1000 (Moodle) e toy.txt (enunciado)
│   └── outputs/                        gerado pelos comandos, não editar à mão
│       ├── runs/                       um JSON por rodada (cflp-run)
│       └── tables/                     tabelas-resumo (cflp-table)
└── docs/
    ├── moodle/                         enunciado e critérios (assignment/), slides (lectures/), leituras (readings/)
    ├── report/                         relatório final
    └── presentation/                   slides da apresentação
```

Cada arquivo de `src/` tem uma única responsabilidade e abre com uma docstring que explica a parte do método que
ele implementa: formulação, decisões de projeto e de onde vêm (aula, literatura ou testes feitos durante o
desenvolvimento), custo computacional e referências. Só `src/` tem `__init__.py`; as subpastas são importadas
como *namespace packages* (PEP 420), sempre pelo caminho completo do módulo, por exemplo
`from src.metaheuristics.pso.algorithm import pso`.

Os caminhos das pastas de dados e a lista das 13 instâncias ficam em `src/utils/paths.py`.

## Como rodar, passo a passo

Os comandos abaixo são para o PowerShell (Windows). No Linux/macOS são os mesmos, trocando só a ativação do
ambiente indicada no passo 3.

**1. Instale os pré-requisitos.** Python 3.11 ou mais novo (o projeto usa 3.14, ver `.python-version`), git e
[uv](https://docs.astral.sh/uv/), que cria o ambiente e instala as dependências:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**2. Baixe o código** e entre na pasta:

```powershell
git clone https://github.com/RyanCunhaCosta/PESC-CPS783.git
cd PESC-CPS783
```

**3. Crie o ambiente.** O `uv sync` cria a pasta `.venv`, instala numpy, numba, pandas etc. e o próprio projeto,
e registra os comandos `cflp-run` e `cflp-table`:

```powershell
uv sync
```

Sem uv, dá para fazer o mesmo com o `pip`:

```powershell
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e . pytest jupyter
```

Com o pip, os comandos dos próximos passos ficam sem o `uv run` na frente.

**4. Confira se está tudo funcionando** rodando os testes (leva menos de um minuto):

```powershell
uv run pytest
```

**5. Abra o notebook** `notebooks/assignment.ipynb`. Ele explica cada parte do método e roda tudo na instância
de exemplo (toy). No VS Code, abra o arquivo e escolha o kernel da pasta `.venv`. Pelo navegador:

```powershell
uv run --with jupyterlab jupyter lab notebooks/assignment.ipynb
```

**6. Faça um teste rápido dos experimentos**: I_50, 2 sementes, 10% do tempo do trabalho. As rodadas vão para
`data/outputs/runs/`.

```powershell
uv run cflp-run --instances I_50 --seeds 2 --time-factor 0.1
```

**7. Rode os experimentos completos** (13 instâncias × 4 MHs × 10 sementes, `J` segundos por rodada, cerca de
66 h em sequência). `--processes` roda várias rodadas ao mesmo tempo; use um número menor que o de núcleos do
computador e o mesmo para todas as MHs. Dá para interromper (Ctrl+C) e rodar de novo depois: as rodadas já
gravadas são puladas.

```powershell
uv run cflp-run --processes 6
```

Para rodar só uma parte, por exemplo para dividir entre computadores: `--instances I_50 I_100`,
`--variants G-TS G-PSO-YPL-w_9to4_lin`, `--seeds 5`.

**8. Gere a tabela-resumo** (BIni, Best, Gap, Max, Avg, Std, AvgT) em `data/outputs/tables/summary.md` e `.csv`:

```powershell
uv run cflp-table
```

Sem instalar o pacote, os passos 6 a 8 também funcionam com `python -m src.evaluation.campaign run ...` e
`python -m src.evaluation.campaign table`, a partir da raiz do repositório. No Google Colab, envie a pasta do
projeto e abra `notebooks/assignment.ipynb`.

Outros comandos úteis:

| O quê | Comando (a partir da raiz) |
|---|---|
| Reexecutar o notebook e salvar as saídas | `uv run jupyter nbconvert --to notebook --execute --inplace notebooks/assignment.ipynb` |
| Verificação de estilo e tipos | `uv run ruff check src tests` e `uv run mypy` |
| Ajuda dos comandos | `uv run cflp-run --help` |

### Sobre os experimentos

- O critério de parada é o do trabalho: `J` segundos por rodada (I_50 → 50 s, I_1000 → 1000 s). Uma rodada
  completa das 13 instâncias leva 5.950 s por MH e semente, ou seja, cerca de 66 h para tudo em sequência.
  `--processes` executa rodadas em paralelo; use o mesmo número em todas as MHs para a comparação ser justa.
- Cada rodada grava `data/outputs/runs/<MH>/<instância>/seed_XX.json` com o custo inicial, o melhor custo, os
  tempos, a curva de convergência e a solução. Rodadas já gravadas são puladas, então dá para interromper,
  retomar e dividir o trabalho entre computadores.
- A melhor solução de cada rodada é conferida por um verificador independente
  (`verificar_viabilidade`, em `src/evaluation/solution/feasibility.py`) antes de ser gravada.
- O decodificador do PSO e a busca local do PSO-H rodam compilados com numba. A primeira chamada em cada
  processo compila as funções (alguns segundos) e grava um cache em `__pycache__/`; as rodadas seguintes
  já começam compiladas. Como a parada é por tempo, a compilação não muda a duração da rodada, só quantas
  iterações cabem nela.
- BIni: na TS, cada rodada parte de uma solução aleatória viável sorteada com a sua semente; nos PSOs, a
  construtiva é a gulosa, colocada como uma das partículas do enxame inicial.

## Como criar novas variações

O passo a passo para criar uma heurística construtiva, um movimento de vizinhança, uma variante do PSO, uma
configuração da Busca Tabu ou uma metaheurística nova está em [`CONTRIBUTING.md`](CONTRIBUTING.md).
