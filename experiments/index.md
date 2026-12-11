<!-- Gerado por `uv run cflp-variants` a partir de `experiments/variants/`. Não edite à mão. -->

# Variantes

32 variantes: 32 implementadas e 0 planejadas. A convenção dos nomes está em `experiments/taxonomy.md`, as hipóteses em `experiments/hypotheses.md` e o plano em `experiments/plan.md`. Cada linha vem de um arquivo de `experiments/variants/`.

O alias é o nome curto para gráficos: o algoritmo e, entre parênteses, só o que difere do padrão (construtiva `G`, inércia `w_9to4_lin`, sem extras).

## Tabela de nomes

| Nome | Alias | Constr. | Alg. | Estrutura | Inércia | Extras | Hipótese | Baseline | Status |
|---|---|---|---|---|---|---|---|---|---|
| `D-PSO-YPL-w_9to4_lin` | `PSO-YPL(D)` | D | PSO | YPL | w_9to4_lin | n/a | H1 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `D-TS` | `TS(D)` | D | TS | n/a | n/a | n/a | H1 | `G-TS` | implementada |
| `G-PSO-Y-w_9to4_lin` | `PSO-Y` | G | PSO | Y | w_9to4_lin | n/a | base | n/a | implementada |
| `G-PSO-Y-w_9to4_lin-ord_cost` | `PSO-Y(ord_cost)` | G | PSO | Y | w_9to4_lin | ord_cost | H2 | `G-PSO-Y-w_9to4_lin` | implementada |
| `G-PSO-YP-w_9to4_lin` | `PSO-YP` | G | PSO | YP | w_9to4_lin | n/a | base | `G-PSO-Y-w_9to4_lin` | implementada |
| `G-PSO-YP-w_9to4_lin-p100` | `PSO-YP(p100)` | G | PSO | YP | w_9to4_lin | p100 | H17 | `G-PSO-YP-w_9to4_lin` | implementada |
| `G-PSO-YP-w_9to4_lin-p50` | `PSO-YP(p50)` | G | PSO | YP | w_9to4_lin | p50 | H17 | `G-PSO-YP-w_9to4_lin` | implementada |
| `G-PSO-YP-w_9to4_lin-pr` | `PSO-YP(pr)` | G | PSO | YP | w_9to4_lin | pr | H18 | `G-PSO-YP-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_7_const` | `PSO-YPL(7_const)` | G | PSO | YPL | w_7_const | n/a | H6 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_exp` | `PSO-YPL(9to4_exp)` | G | PSO | YPL | w_9to4_exp | n/a | H5 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_lin` | `PSO-YPL` | G | PSO | YPL | w_9to4_lin | n/a | base | `G-PSO-YP-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_lin-bin_vel` | `PSO-YPL(bin_vel)` | G | PSO | YPL | w_9to4_lin | bin_vel | H10 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_lin-close` | `PSO-YPL(close)` | G | PSO | YPL | w_9to4_lin | close | H9 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_lin-coef_lin` | `PSO-YPL(coef_lin)` | G | PSO | YPL | w_9to4_lin | coef_lin | H7 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_lin-relink` | `PSO-YPL(relink)` | G | PSO | YPL | w_9to4_lin | relink | H12 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_lin-restart` | `PSO-YPL(restart)` | G | PSO | YPL | w_9to4_lin | restart | H8 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_9to4_quad` | `PSO-YPL(9to4_quad)` | G | PSO | YPL | w_9to4_quad | n/a | H5 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_adapt` | `PSO-YPL(adapt)` | G | PSO | YPL | w_adapt | n/a | H4 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-PSO-YPL-w_adapt-close-restart` | `PSO-YPL(adapt+close+restart)` | G | PSO | YPL | w_adapt | close, restart | H13 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `G-TS` | `TS` | G | TS | n/a | n/a | n/a | base | n/a | implementada |
| `G-TS-n22` | `TS(n22)` | G | TS | n/a | n/a | n22 | H11 | `G-TS` | implementada |
| `G-TS-n2flex` | `TS(n2flex)` | G | TS | n/a | n/a | n2flex | H14 | `G-TS-n22` | implementada |
| `G-TS-n2flex-pr` | `TS(n2flex+pr)` | G | TS | n/a | n/a | n2flex, pr | H18 | `G-TS-n2flex` | implementada |
| `G-TS-n2flex-tabu_jc20` | `TS(n2flex+tabu_jc20)` | G | TS | n/a | n/a | n2flex, tabu_jc20 | H16 | `G-TS-n2flex` | implementada |
| `G-TS-relink` | `TS(relink)` | G | TS | n/a | n/a | relink | H12 | `G-TS` | implementada |
| `G-TS-tabu_jc20` | `TS(tabu_jc20)` | G | TS | n/a | n/a | tabu_jc20 | H16 | `G-TS` | implementada |
| `R-PSO-YPL-w_9to4_lin` | `PSO-YPL(R)` | R | PSO | YPL | w_9to4_lin | n/a | H3 | `G-PSO-YPL-w_9to4_lin` | implementada |
| `R-TS` | `TS(R)` | R | TS | n/a | n/a | n/a | H3 | `G-TS` | implementada |
| `T-TS` | `TS(T)` | T | TS | n/a | n/a | n/a | H15 | `G-TS` | implementada |
| `T-TS-n2flex` | `TS(T+n2flex)` | T | TS | n/a | n/a | n2flex | H15 | `G-TS-n2flex` | implementada |
| `T-TS-n2flex-tabu_jc20` | `TS(T+n2flex+tabu_jc20)` | T | TS | n/a | n/a | n2flex, tabu_jc20 | H16 | `T-TS-n2flex` | implementada |
| `T-TS-tabu_jc20` | `TS(T+tabu_jc20)` | T | TS | n/a | n/a | tabu_jc20 | H16 | `T-TS` | implementada |

## Por hipótese

### H1

- `D-PSO-YPL-w_9to4_lin` (implementada): construtiva `D` (gulosa por demanda decrescente) em vez de `G` (gulosa por custo de transporte).
- `D-TS` (implementada): construtiva `D` (gulosa por demanda decrescente) em vez de `G` (gulosa por custo de transporte).

### H2

- `G-PSO-Y-w_9to4_lin-ord_cost` (implementada): ordem fixa de atendimento por custo de transporte, em vez de por demanda decrescente.

### H3

- `R-PSO-YPL-w_9to4_lin` (implementada): a partícula semente é uma solução aleatória viável, em vez da gulosa.
- `R-TS` (implementada): construtiva aleatória (sorteada com a semente) em vez da gulosa.

### H4

- `G-PSO-YPL-w_adapt` (implementada): inércia adaptativa (ajustada pela taxa de partículas que melhoram), em vez do cronograma linear.

### H5

- `G-PSO-YPL-w_9to4_exp` (implementada): a inércia cai de 0,9 a 0,4 de forma exponencial no tempo, em vez de linear.
- `G-PSO-YPL-w_9to4_quad` (implementada): a inércia cai de 0,9 a 0,4 de forma quadrática no tempo, em vez de linear.

### H6

- `G-PSO-YPL-w_7_const` (implementada): inércia constante em 0,7 (`w_inicial = w_final = 0,7`) em vez de 0,9 a 0,4.

### H7

- `G-PSO-YPL-w_9to4_lin-coef_lin` (implementada): c1 e c2 variam linearmente no tempo (c1 de 1,5 a 1,2 e c2 de 1,5 a 1,8), em vez de constantes em 2,0.

### H8

- `G-PSO-YPL-w_9to4_lin-restart` (implementada): reinicializa os 40% piores quando o gbest não melhora por L iterações, em vez de nunca reiniciar.

### H9

- `G-PSO-YPL-w_9to4_lin-close` (implementada): a busca local ganha o movimento de fechar uma facilidade e realocar toda a sua demanda.

### H10

- `G-PSO-YPL-w_9to4_lin-bin_vel` (implementada): a abertura é sorteada por `sig(v)` (velocidade), em vez de `sig(x)` (posição).

### H11

- `G-TS-n22` (implementada): inclui a vizinhança N2_2 na avaliação da vizinhança.

### H12

- `G-PSO-YPL-w_9to4_lin-relink` (implementada): aplica path relinking entre soluções elite (gbest e pbests) sobre o vetor de abertura `y`.
- `G-TS-relink` (implementada): aplica path relinking entre soluções elite visitadas pela Busca Tabu.

### H13

- `G-PSO-YPL-w_adapt-close-restart` (implementada): combina inércia adaptativa, fechamento de facilidade e reinício (exemplo; depende dos resultados).

### H14

- `G-TS-n2flex` (implementada): em vez de N2 e N2_2 como movimentos separados, cada par de clientes e facilidades tem uma única troca, a

### H15

- `T-TS` (implementada): construtiva `T` (gulosa com os empates sorteados com a semente) em vez da gulosa `G` (empates pelo índice).
- `T-TS-n2flex` (implementada): a gulosa inicial tem os empates sorteados com a semente (`T`), em vez de resolvidos pelo índice.

### H16

- `G-TS-n2flex-tabu_jc20` (implementada): a lista tabu tem (J + C)/20 posições, em vez de 8.
- `G-TS-tabu_jc20` (implementada): a lista tabu tem (J + C)/20 posições, em vez de 8.
- `T-TS-n2flex-tabu_jc20` (implementada): a lista tabu tem (J + C)/20 posições, em vez de 8.
- `T-TS-tabu_jc20` (implementada): a lista tabu tem (J + C)/20 posições, em vez de 8.

### H17

- `G-PSO-YP-w_9to4_lin-p100` (implementada): o enxame tem 100 partículas (n_particulas passa de 30 para 100).
- `G-PSO-YP-w_9to4_lin-p50` (implementada): o enxame tem 50 partículas (n_particulas passa de 30 para 50).

### H18

- `G-PSO-YP-w_9to4_lin-pr` (implementada): depois do prazo J, o path relinking sobre a elite usa até J/10 segundos a mais (path_relinking passa de False
- `G-TS-n2flex-pr` (implementada): depois do prazo J, o path relinking sobre a elite usa até J/10 segundos a mais (path_relinking passa de False
