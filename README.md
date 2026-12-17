# CPS783: Busca Tabu e PSO para o CFLP com conflitos

Trabalho computacional da disciplina **CPS783 – Metaheurísticas em Otimização Combinatória**
(PESC/COPPE/UFRJ, 2026/3, profa. Laura). Grupo: Renan Barbosa e Ryan Costa.

O problema é o de localização de facilidades capacitadas com múltiplas fontes e pares de clientes
conflitantes: decidir quais facilidades abrir e quanto cada uma envia a cada cliente, atendendo toda a
demanda, respeitando as capacidades e sem que uma facilidade atenda dois clientes em conflito, com o menor
custo fixo mais custo de transporte. O enunciado completo está em
[`docs/moodle/assignment/statement.md`](docs/moodle/assignment/statement.md) e os critérios de avaliação em
[`docs/moodle/assignment/grading_criteria.md`](docs/moodle/assignment/grading_criteria.md).

Metaheurísticas implementadas: Busca Tabu (ponto a ponto) e PSO com decodificador guloso (populacional), em 40
variantes. Cada variante é um arquivo em [`src/experiments/variants/`](src/experiments/variants/), nomeado pela
taxonomia em [`experiments/taxonomy.md`](experiments/taxonomy.md)
(`<construtiva>-<algoritmo>[-<estrutura>-<inércia>][-extras]`). A construtiva é `G` gulosa, `T` gulosa com
desempate sorteado, `D` por demanda ou `R` aleatória. As principais variantes, expostas na apresentação do trabalho, foram:

| Nome | Tipo | Descrição |
|---|---|---|
| `G-TS-n2flex` | ponto a ponto | Busca Tabu com as vizinhanças N1 (realocação) e N2 (a melhor entre troca total ou parcial), avaliação por delta vetorizada, partindo da gulosa - lista tabu de tamanho 8 |
| `G-TS-n2flex-tabu_jc20` | ponto a ponto | a mesma Busca Tabu, mas com tamanho de lista dependente da instância |
| `T-TS-n2flex` | ponto a ponto | Busca Tabu idêntica à variante G-TS-n2flex, mas há sorteio para desempatar ordenação |
| `T-TS-n2flex-tabu_jc20` | ponto a ponto | a mesma Busca Tabu anterior, mas com tamanho de lista dependente da instância |

| `G-PSO-Y-w_9to4_lin` | populacional | PSO com partícula só de abertura `y`; clientes em ordem fixa por demanda |
| `G-PSO-YP-w_9to4_lin` | populacional | PSO com abertura `y` e prioridade dos clientes |
| `G-PSO-YPL-w_9to4_lin` | populacional | PSO-YP com busca local no gbest (PSO híbrido) |

| `G-PSO-YP-w_9to4_lin-pr` | populacional | PSO com abertura `y` e prioridade dos clientes coom aplicação de path-relinking no final |
| `G-TS-n2flex-pr` | ponto a ponto | idêntica à G-TS-n2flex, mas com aplicação de path-relinking no final |



Nos textos e no notebook, as três variantes do PSO aparecem também como PSO-Y, PSO-P e PSO-H.

As outras variantes ligam um recurso por vez sobre uma base (outra inércia, troca flexível, reinício, path
relinking etc.). A lista completa, com hipóteses e baselines, está em [`experiments/index.md`](experiments/index.md)
(gerada por `uv run cflp-variants`).

Para entender o código, comece pelo notebook [`notebooks/assignment.ipynb`](notebooks/assignment.ipynb), que
explica cada parte e roda tudo na instância de exemplo.

## Estrutura

```
├── src/                                código (pacote Python `src`), uma pasta por camada
│   ├── domain/                         o problema: instance (classe da professora), solution (y, X), result,
│   │                                   objective (função objetivo), feasibility (verificador independente)
│   ├── utils/                          paths (pastas e instâncias), instance_reader, timing (prazo), markdown
│   ├── heuristics/
│   │   ├── constructive/               allocation (esquema comum), greedy (gulosa, desempate, demanda), randomized
│   │   ├── decoder/                    representation (posição da partícula), decoder (+ núcleo numba)
│   │   ├── neighborhoods/              moves, state, um arquivo por movimento (relocation N1, swap N2, partial_swap,
│   │   │                               flexible_swap) e neighborhood, que junta os movimentos
│   │   ├── local_search/               busca local de primeira melhora e seu núcleo numba
│   │   └── relinking/                  elite, opening_space (relink no vetor y), allocation_space (path relinking
│   │                                   nas alocações), after_search (PR depois do prazo), parameters
│   ├── exact/                          milp (ótimo da toy)
│   ├── metaheuristics/
│   │   ├── stopping.py                 critério de parada
│   │   ├── stages.py                   variantes em etapas (TS + TS, TS + PSO) com elite compartilhada
│   │   ├── tabu_search/                parameters, tabu_list, selection (aspiração), algorithm (laço)
│   │   └── pso/                        parameters, encoding (chaves aleatórias ou binário), dynamics, swarm,
│   │                                   incumbent (melhor da rodada), extensions (recursos opcionais), algorithm
│   ├── experiments/                    catalog, runner (uma rodada), run_records (JSON), variant_info (fichas e
│   │   │                               diferenças), progress (barras), cli (comandos)
│   │   └── variants/                   um .py por variante (NOME, CONSTRUTIVA, PARAMETROS) e _modelo.py
│   └── reporting/                      summary_table (BIni/Best/Gap...) e viewer (página com corte do tempo)
├── experiments/                        documentação dos experimentos: taxonomia, hipóteses, plano, diagrama e o
│                                       índice gerado das variantes
├── tools/                              migrate_run_records.py (conversão única dos JSONs para o formato 2)
├── tests/                              testes (pytest), um arquivo por pasta de src/; golden/ e references/
├── notebooks/
│   ├── assignment.ipynb                  apresentação do trabalho na toy
│   └── history/                      notebooks originais (Busca Tabu v1 e v2, PSO), só como registro
├── data/
│   ├── inputs/                         instâncias: I_50 a I_1000 (Moodle) e toy.txt (enunciado)
│   └── outputs/                        gerado pelos comandos, não editar à mão
│       ├── runs/                       um JSON por rodada (cflp-run)
│       ├── tables/                     tabelas-resumo (cflp-table)
│       └── viewer.html                 página com corte do tempo (cflp-viewer, fora do git)
└── docs/
    ├── moodle/                         enunciado e critérios (assignment/), slides (lectures/), leituras (readings/)
    ├── report/                         relatório final
    └── presentation/                   slides da apresentação
```

Cada arquivo de `src/` tem uma única responsabilidade e abre com uma docstring que explica a parte do método que
ele implementa: formulação, decisões de projeto e de onde vêm (aula, literatura ou testes feitos durante o
desenvolvimento), custo computacional e referências. As subpastas são, na maioria, *namespace packages*
(PEP 420), importadas sempre pelo caminho completo do módulo, por exemplo
`from src.metaheuristics.pso.algorithm import pso`. Cada camada só importa as de cima na árvore acima
(`domain` ← `utils` ← `heuristics`/`exact` ← `metaheuristics` ← `experiments` ← `reporting`), o que
`tests/test_layers.py` confere; a exceção é a linha de comando.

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
e registra os comandos `cflp-run`, `cflp-table`, `cflp-variants`, `cflp-diff` e `cflp-viewer`:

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

**4. Confira se está tudo funcionando** rodando os testes (cerca de um minuto). Os testes marcados como lentos
(a referência das 40 variantes, a campanha curta e os registros gravados) ficam de fora; `-m slow` roda só eles
(cerca de dois minutos):

```powershell
uv run pytest
```

```powershell
uv run pytest -m slow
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

**7. Rode os experimentos completos** (13 instâncias × 40 variantes × 10 sementes, `J` segundos por rodada, cerca
de 680 h em sequência). `--processes` roda várias rodadas ao mesmo tempo; use um número menor que o de núcleos do
computador e o mesmo para todas as variantes. Dá para interromper (Ctrl+C) e rodar de novo depois: as rodadas já
gravadas são puladas.

```powershell
uv run cflp-run --processes 6
```

Para rodar só uma parte, por exemplo para dividir entre computadores: `--instances I_50 I_100`,
`--variants G-TS G-PSO-YPL-w_9to4_lin`, `--hypothesis H9` (as variantes da hipótese e os baselines delas),
`--seeds 5`.

**8. Gere a tabela-resumo** (BIni, Best, Gap, Max, Avg, Std, AvgT) em `data/outputs/tables/summary.md` e `.csv`:

```powershell
uv run cflp-table
```

**9. Abra o visualizador**, uma página com o custo de cada variante em 10%, 20%, ..., 100% do tempo (gravada em
`data/outputs/viewer.html` e aberta no navegador):

```powershell
uv run cflp-viewer
```

Sem instalar o pacote, os passos 6 a 9 também funcionam com `python -m src.experiments run ...`,
`python -m src.experiments table` e assim por diante, a partir da raiz do repositório. No Google Colab, envie a pasta do
projeto e abra `notebooks/assignment.ipynb`.

Outros comandos úteis:

| O quê | Comando (a partir da raiz) |
|---|---|
| Reexecutar o notebook e salvar as saídas | `uv run jupyter nbconvert --to notebook --execute --inplace notebooks/assignment.ipynb` |
| Verificação de estilo e tipos | `uv run ruff check src tests tools` e `uv run mypy` |
| Listar as variantes (nome, hipótese, baseline) | `uv run cflp-variants --list` |
| Regenerar `experiments/index.md` | `uv run cflp-variants` |
| O que muda entre duas variantes | `uv run cflp-diff G-PSO-YP-w_9to4_lin G-PSO-YPL-w_9to4_lin` |
| Ajuda dos comandos | `uv run cflp-run --help` |

### Sobre os experimentos

- O critério de parada é o do trabalho: `J` segundos por rodada (I_50 → 50 s, I_1000 → 1000 s). As 13 instâncias
  somam 5.950 s por variante e semente; as 10 variantes com path relinking ou o controle de tempo `t110` usam até
  1,1 J. Ao todo, cerca de 680 h em sequência. `--processes` executa rodadas em paralelo; use o mesmo número em
  todas as variantes para a comparação ser justa.
- Cada rodada grava `data/outputs/runs/<variante>/<instância>/seed_XX.json` com o custo inicial, o melhor custo,
  os tempos, a curva de convergência, a solução e os parâmetros (formato 2, `versao_registro`). Rodadas já gravadas são puladas, então dá para interromper,
  retomar e dividir o trabalho entre computadores.
- A melhor solução de cada rodada é conferida por um verificador independente
  (`verificar_viabilidade`, em `src/domain/feasibility.py`) antes de ser gravada.
- O decodificador do PSO e a busca local do PSO-H rodam compilados com numba. A primeira chamada em cada
  processo compila as funções (alguns segundos) e grava um cache em `__pycache__/`; as rodadas seguintes
  já começam compiladas. Como a parada é por tempo, a compilação não muda a duração da rodada, só quantas
  iterações cabem nela.
- BIni é o custo da construtiva da variante (a letra inicial do nome). A Busca Tabu parte dela; o PSO a coloca
  como uma das partículas do enxame inicial. A gulosa e a por demanda são determinísticas; a gulosa com
  desempate e a aleatória usam a semente da rodada.

## Como criar novas variações

O passo a passo para criar uma heurística construtiva, um movimento de vizinhança, uma variante do PSO, uma
configuração da Busca Tabu ou uma metaheurística nova está em [`CONTRIBUTING.md`](CONTRIBUTING.md).
