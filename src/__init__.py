r"""Metaheurísticas para o CFLP de múltiplas fontes com pares de clientes conflitantes.

Pacote do trabalho computacional da disciplina CPS783 (PESC/COPPE/UFRJ, 2026/3).

Problema
--------
Há um conjunto $J$ de facilidades candidatas, cada uma com capacidade
$s_j$ e custo fixo de abertura $f_j$, e um conjunto $I$ de
clientes, cada um com demanda $d_i$. Enviar uma unidade da facilidade
$j$ ao cliente $i$ custa $c_{ij}$. Um conjunto $P$ de
pares de clientes não pode ser atendido pela mesma facilidade. Com
$y_j \in \{0, 1\}$ (facilidade aberta) e $x_{ij} \in \mathbb{Z}_+$
(quantidade enviada):

    \min \; \sum_{j} f_j y_j + \sum_{i}\sum_{j} c_{ij} x_{ij}

sujeito a

    \sum_j x_{ij} = d_i \;\; \forall i, \qquad
    \sum_i x_{ij} \le s_j y_j \;\; \forall j, \qquad
    x_{uj} \, x_{vj} = 0 \;\; \forall (u, v) \in P, \forall j.

Um cliente pode ser atendido por mais de uma facilidade (múltiplas fontes). A
restrição de conflito é não linear como escrita acima; o modelo exato em
``src/exact/milp.py`` a lineariza com variáveis binárias de uso.

Organização
-----------
As subpastas são, na maioria, "namespace packages" (PEP 420), e cada arquivo abre com
uma docstring que explica a parte do método que ele implementa. Cada camada só importa
as de cima desta tabela (``tests/test_layers.py`` confere); a exceção é a linha de
comando, ``src/experiments/cli.py``.

==================================  ==========================================================
Pasta                               Conteúdo
==================================  ==========================================================
``src/domain``                      o problema: instância, solução, resultado, função objetivo, viabilidade
``src/utils``                       caminhos, leitura das instâncias, prazo e tabelas Markdown
``src/heuristics``                  construtivas, decodificador, vizinhanças, busca local e path relinking
``src/exact``                       modelo exato (MILP), para conferir o ótimo da toy
``src/metaheuristics``              critério de parada, Busca Tabu (ponto a ponto) e PSO (populacional)
``src/experiments``                 variantes, catálogo, rodadas, registros JSON e linha de comando
``src/reporting``                   tabela-resumo e visualizador com corte do tempo
==================================  ==========================================================

Fluxo de uma rodada
-------------------
1. ler a instância (``src/utils/instance_reader.py``);
2. gerar a solução inicial com uma construtiva (``src/heuristics/constructive``);
3. executar a metaheurística até o critério de parada (``J`` segundos no trabalho);
4. conferir a melhor solução com o verificador independente (``src/domain/feasibility.py``);
5. gravar o registro da rodada (``src/experiments/run_records.py``) e, ao final, calcular a tabela
   (``src/reporting/summary_table.py``).

Referências gerais
------------------
- Blum, C.; Roli, A. (2003). Metaheuristics in combinatorial optimization: overview
  and conceptual comparison. *ACM Computing Surveys*, 35(3), 268-308.
- Notas de aula de CPS783, temas 8 (Busca Tabu) e 10 (PSO), 2026/3.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("cflp-metaheuristicas")
except PackageNotFoundError:  # rodando direto do repositório, sem instalar
    __version__ = "desconhecida"
