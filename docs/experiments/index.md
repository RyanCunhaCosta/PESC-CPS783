<!-- Gerado por `uv run cflp-variants` a partir de `src/experiments/variants/`. Não edite à mão. -->

# Variantes

40 variantes. A convenção dos nomes está em `docs/experiments/taxonomy.md`, as hipóteses em `docs/experiments/hypotheses.md` e os experimentos em `docs/experiments/experiments.md`. Cada linha vem de um arquivo de `src/experiments/variants/`.

O alias é o nome curto para gráficos: o algoritmo e, entre parênteses, só o que difere do padrão (construtiva `G`, inércia `w_9to4_lin`, sem extras).

## Tabela de nomes

| Nome | Alias | Constr. | Alg. | Estrutura | Inércia | Extras | Hipótese | Baseline |
|---|---|---|---|---|---|---|---|---|
| `D-PSO-YPL-w_9to4_lin` | `PSO-YPL(D)` | D | PSO | YPL | w_9to4_lin | n/a | H1 | `G-PSO-YPL-w_9to4_lin` |
| `D-TS` | `TS(D)` | D | TS | n/a | n/a | n/a | H1 | `G-TS` |
| `G-PSO-Y-w_9to4_lin` | `PSO-Y` | G | PSO | Y | w_9to4_lin | n/a | base | n/a |
| `G-PSO-Y-w_9to4_lin-ord_cost` | `PSO-Y(ord_cost)` | G | PSO | Y | w_9to4_lin | ord_cost | H2 | `G-PSO-Y-w_9to4_lin` |
| `G-PSO-YP-w_9to4_lin` | `PSO-YP` | G | PSO | YP | w_9to4_lin | n/a | base | `G-PSO-Y-w_9to4_lin` |
| `G-PSO-YP-w_9to4_lin-p100` | `PSO-YP(p100)` | G | PSO | YP | w_9to4_lin | p100 | H17 | `G-PSO-YP-w_9to4_lin` |
| `G-PSO-YP-w_9to4_lin-p50` | `PSO-YP(p50)` | G | PSO | YP | w_9to4_lin | p50 | H17 | `G-PSO-YP-w_9to4_lin` |
| `G-PSO-YP-w_9to4_lin-pr` | `PSO-YP(pr)` | G | PSO | YP | w_9to4_lin | pr | H18 | `G-PSO-YP-w_9to4_lin` |
| `G-PSO-YP-w_9to4_lin-pr_e5` | `PSO-YP(pr_e5)` | G | PSO | YP | w_9to4_lin | pr_e5 | H21 | `G-PSO-YP-w_9to4_lin-pr` |
| `G-PSO-YP-w_9to4_lin-pr_e50` | `PSO-YP(pr_e50)` | G | PSO | YP | w_9to4_lin | pr_e50 | H21 | `G-PSO-YP-w_9to4_lin-pr` |
| `G-PSO-YP-w_9to4_lin-pr_per` | `PSO-YP(pr_per)` | G | PSO | YP | w_9to4_lin | pr_per | H22 | `G-PSO-YP-w_9to4_lin-pr` |
| `G-PSO-YP-w_9to4_lin-pr_rand` | `PSO-YP(pr_rand)` | G | PSO | YP | w_9to4_lin | pr_rand | H21 | `G-PSO-YP-w_9to4_lin-pr` |
| `G-PSO-YP-w_9to4_lin-t110` | `PSO-YP(t110)` | G | PSO | YP | w_9to4_lin | t110 | H19 | `G-PSO-YP-w_9to4_lin` |
| `G-PSO-YPL-w_7_const` | `PSO-YPL(7_const)` | G | PSO | YPL | w_7_const | n/a | H6 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_exp` | `PSO-YPL(9to4_exp)` | G | PSO | YPL | w_9to4_exp | n/a | H5 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_lin` | `PSO-YPL` | G | PSO | YPL | w_9to4_lin | n/a | base | `G-PSO-YP-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_lin-bin_vel` | `PSO-YPL(bin_vel)` | G | PSO | YPL | w_9to4_lin | bin_vel | H10 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_lin-close` | `PSO-YPL(close)` | G | PSO | YPL | w_9to4_lin | close | H9 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_lin-coef_lin` | `PSO-YPL(coef_lin)` | G | PSO | YPL | w_9to4_lin | coef_lin | H7 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_lin-relink` | `PSO-YPL(relink)` | G | PSO | YPL | w_9to4_lin | relink | H12 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_lin-restart` | `PSO-YPL(restart)` | G | PSO | YPL | w_9to4_lin | restart | H8 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_9to4_quad` | `PSO-YPL(9to4_quad)` | G | PSO | YPL | w_9to4_quad | n/a | H5 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_adapt` | `PSO-YPL(adapt)` | G | PSO | YPL | w_adapt | n/a | H4 | `G-PSO-YPL-w_9to4_lin` |
| `G-PSO-YPL-w_adapt-close-restart` | `PSO-YPL(adapt+close+restart)` | G | PSO | YPL | w_adapt | close, restart | H13 | `G-PSO-YPL-w_9to4_lin` |
| `G-TS` | `TS` | G | TS | n/a | n/a | n/a | base | n/a |
| `G-TS-n22` | `TS(n22)` | G | TS | n/a | n/a | n22 | H11 | `G-TS` |
| `G-TS-n2flex` | `TS(n2flex)` | G | TS | n/a | n/a | n2flex | H14 | `G-TS-n22` |
| `G-TS-n2flex-pr` | `TS(n2flex+pr)` | G | TS | n/a | n/a | n2flex, pr | H18 | `G-TS-n2flex` |
| `G-TS-n2flex-pr_mix` | `TS(n2flex+pr_mix)` | G | TS | n/a | n/a | n2flex, pr_mix | H20 | `G-TS-n2flex-pr` |
| `G-TS-n2flex-pr_pso` | `TS(n2flex+pr_pso)` | G | TS | n/a | n/a | n2flex, pr_pso | H20 | `G-TS-n2flex-pr` |
| `G-TS-n2flex-t110` | `TS(n2flex+t110)` | G | TS | n/a | n/a | n2flex, t110 | H19 | `G-TS-n2flex` |
| `G-TS-n2flex-tabu_jc20` | `TS(n2flex+tabu_jc20)` | G | TS | n/a | n/a | n2flex, tabu_jc20 | H16 | `G-TS-n2flex` |
| `G-TS-relink` | `TS(relink)` | G | TS | n/a | n/a | relink | H12 | `G-TS` |
| `G-TS-tabu_jc20` | `TS(tabu_jc20)` | G | TS | n/a | n/a | tabu_jc20 | H16 | `G-TS` |
| `R-PSO-YPL-w_9to4_lin` | `PSO-YPL(R)` | R | PSO | YPL | w_9to4_lin | n/a | H3 | `G-PSO-YPL-w_9to4_lin` |
| `R-TS` | `TS(R)` | R | TS | n/a | n/a | n/a | H3 | `G-TS` |
| `T-TS` | `TS(T)` | T | TS | n/a | n/a | n/a | H15 | `G-TS` |
| `T-TS-n2flex` | `TS(T+n2flex)` | T | TS | n/a | n/a | n2flex | H15 | `G-TS-n2flex` |
| `T-TS-n2flex-tabu_jc20` | `TS(T+n2flex+tabu_jc20)` | T | TS | n/a | n/a | n2flex, tabu_jc20 | H16 | `T-TS-n2flex` |
| `T-TS-tabu_jc20` | `TS(T+tabu_jc20)` | T | TS | n/a | n/a | tabu_jc20 | H16 | `T-TS` |

## Por hipótese

### H1

- `D-PSO-YPL-w_9to4_lin`: construtiva `D` (gulosa por demanda decrescente) em vez de `G` (gulosa por custo de transporte).
- `D-TS`: construtiva `D` (gulosa por demanda decrescente) em vez de `G` (gulosa por custo de transporte).

### H2

- `G-PSO-Y-w_9to4_lin-ord_cost`: ordem fixa de atendimento por custo de transporte, em vez de por demanda decrescente.

### H3

- `R-PSO-YPL-w_9to4_lin`: a partícula semente é uma solução aleatória viável, em vez da gulosa.
- `R-TS`: construtiva aleatória (sorteada com a semente) em vez da gulosa.

### H4

- `G-PSO-YPL-w_adapt`: inércia adaptativa (ajustada pela taxa de partículas que melhoram), em vez do cronograma linear.

### H5

- `G-PSO-YPL-w_9to4_exp`: a inércia cai de 0,9 a 0,4 de forma exponencial no tempo, em vez de linear.
- `G-PSO-YPL-w_9to4_quad`: a inércia cai de 0,9 a 0,4 de forma quadrática no tempo, em vez de linear.

### H6

- `G-PSO-YPL-w_7_const`: inércia constante em 0,7 (`w_inicial = w_final = 0,7`) em vez de 0,9 a 0,4.

### H7

- `G-PSO-YPL-w_9to4_lin-coef_lin`: c1 e c2 variam linearmente no tempo (c1 de 1,5 a 1,2 e c2 de 1,5 a 1,8), em vez de constantes em 2,0.

### H8

- `G-PSO-YPL-w_9to4_lin-restart`: reinicializa os 40% piores quando o gbest não melhora por L iterações, em vez de nunca reiniciar.

### H9

- `G-PSO-YPL-w_9to4_lin-close`: a busca local ganha o movimento de fechar uma facilidade e realocar toda a sua demanda.

### H10

- `G-PSO-YPL-w_9to4_lin-bin_vel`: a abertura é sorteada por `sig(v)` (velocidade), em vez de `sig(x)` (posição).

### H11

- `G-TS-n22`: inclui a vizinhança N2_2 na avaliação da vizinhança.

### H12

- `G-PSO-YPL-w_9to4_lin-relink`: aplica path relinking entre soluções elite (gbest e pbests) sobre o vetor de abertura `y`.
- `G-TS-relink`: aplica path relinking entre soluções elite visitadas pela Busca Tabu.

### H13

- `G-PSO-YPL-w_adapt-close-restart`: combina inércia adaptativa, fechamento de facilidade e reinício (exemplo; depende dos resultados).

### H14

- `G-TS-n2flex`: em vez de N2 e N2_2 como movimentos separados, cada par de clientes e facilidades tem uma única troca, a

### H15

- `T-TS`: construtiva `T` (gulosa com os empates sorteados com a semente) em vez da gulosa `G` (empates pelo índice).
- `T-TS-n2flex`: a gulosa inicial tem os empates sorteados com a semente (`T`), em vez de resolvidos pelo índice.

### H16

- `G-TS-n2flex-tabu_jc20`: a lista tabu tem (J + C)/20 posições, em vez de 8.
- `G-TS-tabu_jc20`: a lista tabu tem (J + C)/20 posições, em vez de 8.
- `T-TS-n2flex-tabu_jc20`: a lista tabu tem (J + C)/20 posições, em vez de 8.
- `T-TS-tabu_jc20`: a lista tabu tem (J + C)/20 posições, em vez de 8.

### H17

- `G-PSO-YP-w_9to4_lin-p100`: o enxame tem 100 partículas (n_particulas passa de 30 para 100).
- `G-PSO-YP-w_9to4_lin-p50`: o enxame tem 50 partículas (n_particulas passa de 30 para 50).

### H18

- `G-PSO-YP-w_9to4_lin-pr`: depois do prazo J, o path relinking sobre a elite usa até J/10 segundos a mais (path_relinking passa de False
- `G-TS-n2flex-pr`: depois do prazo J, o path relinking sobre a elite usa até J/10 segundos a mais (path_relinking passa de False

### H19

- `G-PSO-YP-w_9to4_lin-t110`: o prazo passa de J para 1,1 J (o mesmo tempo total de `-pr`).
- `G-TS-n2flex-t110`: o prazo passa de J para 1,1 J (o mesmo tempo total das variantes com path relinking).

### H20

- `G-TS-n2flex-pr_mix`: o prazo J é dividido em três etapas (n2flex, n2flex com lista tabu (J+C)/20 e n22) que alimentam a mesma elite; o path relinking final usa até J/10 a mais.
- `G-TS-n2flex-pr_pso`: metade do prazo J é da Busca Tabu e metade do PSO-YP; os dois alimentam a mesma elite e o path relinking final usa até J/10 a mais.

### H21

- `G-PSO-YP-w_9to4_lin-pr_e5`: a capacidade da elite passa de 20 para 5 (path_relinking.elite).
- `G-PSO-YP-w_9to4_lin-pr_e50`: a capacidade da elite passa de 20 para 50 (path_relinking.elite).
- `G-PSO-YP-w_9to4_lin-pr_rand`: a guia é sorteada entre as outras soluções da elite, em vez de ser a mais distante da inicial (path_relinking.guia).

### H22

- `G-PSO-YP-w_9to4_lin-pr_per`: três path relinkings dentro do prazo J (a 25%, 50% e 75%, até J/40 cada) além do final; a solução melhor entra no enxame (path_relinking.periodicos = 3).
