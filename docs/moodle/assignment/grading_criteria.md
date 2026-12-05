# Instruções / critérios do trabalho computacional (Moodle)

Transcrição da página "Instruções" (https://moodle.cos.ufrj.br/mod/page/view.php?id=23212),
atualizada pela professora em 29/11/2026, 23:36. Baixada em 30/11/2026.

- Todos os grupos devem rodar sua MH ponto-a-ponto (e variantes) e sua MH populacional (e variantes) para **todas** as instâncias.
- Condição de parada única para todas as instâncias e todos os grupos: **#facilidades segundos** (o número que aparece no nome da instância; ex.: I_50 → 50 s, I_1000 → 1000 s).
- Rodar cada instância **10 vezes para cada MH** (ponto-a-ponto e populacional), com sementes distintas.
- Reportar minimamente, para cada instância:
  - **BIni**: melhor solução inicial encontrada pela heurística construtiva, considerando as 10 rodadas;
  - **Best**: melhor valor encontrado por cada MH nas 10 rodadas;
  - **Gap** = [(BIni − Best) / Best] × 100%;
  - **Max**: maior valor encontrado por cada MH nas 10 rodadas;
  - **AvgV**: valor médio de cada MH nas 10 rodadas;
  - **StdV**: desvio padrão dos valores de cada MH nas 10 rodadas.

Exemplo de tabela resumo dado pela professora (números ilustrativos):

```
==========================================================
TABELA COMPARATIVA DE MÉTRICAS DE DESEMPENHO PARA 10 RODADAS
==========================================================
Inst | MH | BIni    | Best    | Gap   | Max     | Avg     | Std
------------------------------------------------------------------------------
I_50 | SA | 1524.00 | 1466.00 | 3.96% | 1512.00 | 1498.80 | 11.50
I_50 | GA | 1604.00 | 1480.00 | 8.38% | 1598.00 | 1819.80 | 17.49
==========================================================
```

## Instâncias ([`data/inputs/`](../../../data/inputs/))

Mesmo formato da `instancia_toy.txt` (estilo .dat do MiniZinc/OPL): `Facilidades`, `Clientes`,
`Capacidades`, `CustosFixos`, `Demandas`, `CustosTransporte` (matriz `[| ... | ... |]`, uma linha
por cliente e uma coluna por facilidade), `Conflitos` (nº de pares) e `ParesConflitantes` (pares de clientes em **base 1**).

| Instância | Facilidades | Clientes | Pares conflitantes | Tempo limite (s) |
|---|---|---|---|---|
| I_50 | 50 | 115 | 383 | 50 |
| I_100 | 100 | 253 | 1718 | 100 |
| I_150 | 150 | 345 | 3447 | 150 |
| I_200 | 200 | 479 | 6292 | 200 |
| I_250 | 250 | 601 | 9750 | 250 |
| I_300 | 300 | 705 | 13701 | 300 |
| I_400 | 400 | 1012 | 27635 | 400 |
| I_500 | 500 | 1277 | 43632 | 500 |
| I_600 | 600 | 1483 | 59477 | 600 |
| I_700 | 700 | 1733 | 83291 | 700 |
| I_800 | 800 | 2020 | 109668 | 800 |
| I_900 | 900 | 2159 | 126847 | 900 |
| I_1000 | 1000 | 2305 | 142457 | 1000 |

Orçamento de tempo: a soma dos limites dá 5.950 s por rodada. Com 10 rodadas × 2 MHs, isso
dá 119.000 s (~33 h) sequenciais, sem contar as variantes.
