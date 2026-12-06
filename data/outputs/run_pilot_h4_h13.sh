#!/bin/sh
# Piloto das 14 variantes novas (3 instâncias; 5 sementes no PSO e 1 na Busca Tabu, que é determinística)
cd "$(dirname "$0")/../.."
uv run cflp-run --instances I_50 I_300 I_1000 --seeds 5 --processes 6 --variants \
  D-PSO-YPL-w_9to4_lin G-PSO-Y-w_9to4_lin-ord_cost G-PSO-YPL-w_9to4_exp G-PSO-YPL-w_9to4_quad G-PSO-YPL-w_adapt \
  G-PSO-YPL-w_9to4_lin-bin_vel G-PSO-YPL-w_9to4_lin-coef_lin G-PSO-YPL-w_9to4_lin-close \
  G-PSO-YPL-w_9to4_lin-restart G-PSO-YPL-w_9to4_lin-relink G-PSO-YPL-w_adapt-close-restart
uv run cflp-run --instances I_50 I_300 I_1000 --seeds 1 --processes 6 --variants D-TS G-TS-n22 G-TS-relink
# H14 e H15 (a Busca Tabu gulosa é determinística; a T-TS usa 5 sementes)
uv run cflp-run --instances I_50 I_300 I_1000 --seeds 1 --processes 6 --variants G-TS-n2flex
uv run cflp-run --instances I_50 I_300 I_1000 --seeds 5 --processes 6 --variants T-TS
