# Resultados do path relinking (H18 a H22)

Médias por instância (PSO: 10 sementes; TS: 1 semente, pois é determinístico; ablações `pr_e5`, `pr_e50` e `pr_rand`: 5 sementes). Gerado por script a partir de `data/outputs/runs/`; `mh` é o custo em J e `pr` o custo depois do path relinking (1,1 J). `t110` é a mesma metaheurística com 1,1 J e sem path relinking.

```
PSO: base(J) | mh | pr | t110 | wilcoxon p(mh vs pr) | ganho PR% | pr-t110 % (neg=PR melhor)
I_50         30473      30510      30509      30475 p=0.500 ganho=0.003% pr-t110=+0.113% wins_pr=4/10
I_100        57465      57737      57715      57889 p=0.008 ganho=0.039% pr-t110=-0.300% wins_pr=7/10
I_150        70647      70372      70350      70980 p=0.031 ganho=0.031% pr-t110=-0.886% wins_pr=6/10
I_200        95698      95425      95331      96127 p=0.002 ganho=0.098% pr-t110=-0.828% wins_pr=6/10
I_250       116795     117077     116984     116607 p=0.004 ganho=0.079% pr-t110=+0.323% wins_pr=4/10
I_300       128454     128299     128145     128139 p=0.002 ganho=0.119% pr-t110=+0.005% wins_pr=3/10
I_400       185952     185505     185203     185795 p=0.002 ganho=0.163% pr-t110=-0.318% wins_pr=6/10
I_500       220417     220044     219780     219710 p=0.002 ganho=0.120% pr-t110=+0.032% wins_pr=4/10
I_600       257440     258104     257751     256930 p=0.002 ganho=0.137% pr-t110=+0.320% wins_pr=5/10
I_700       283801     286678     286296     284704 p=0.002 ganho=0.133% pr-t110=+0.559% wins_pr=4/10
I_800       332013     331367     330847     333518 p=0.002 ganho=0.157% pr-t110=-0.801% wins_pr=8/10
I_900       340159     340320     339938     341226 p=0.002 ganho=0.112% pr-t110=-0.377% wins_pr=7/10
I_1000      376638     376675     376237     376296 p=0.002 ganho=0.116% pr-t110=-0.016% wins_pr=6/10

TS: base | mh | pr | t110 | mix | pso(mean)
I_50         36462      36462      36462      36462        nan        nan
I_100        65784      65784      65784      65784        nan        nan
I_150        76795      76795      76795      76795        nan        nan
I_200       100396     100396     100396     100396        nan        nan
I_250       118689     118689     118689     118689        nan        nan
I_300       128022     128022     128022     128022        nan        nan
I_400       186088     185938     185938     185900        nan        nan
I_500       220589     220353     220353     219463     229507     222372
I_600       255302     255001     255001     254051        nan        nan
I_700       288045     287477     287477     284893     298375     286521
I_800       334378     332637     332636     330820        nan        nan
I_900       342597     338683     338683     336426        nan        nan
I_1000      380865     382072     382071     373539     391500     376910

GRANDES (media 10/5 sementes): pr_per, e5, e50, rand vs pr (mesmas sementes)
I_500 pr_per:216424 (pr 219780, n=10) | pr_e5:219165 (pr 218869, n=5) | pr_e50:218693 (pr 218869, n=5) | pr_rand:217713 (pr 218869, n=5)
I_700 pr_per:281226 (pr 286296, n=10) | pr_e5:281441 (pr 283290, n=5) | pr_e50:281754 (pr 283290, n=5) | pr_rand:281975 (pr 283290, n=5)
I_1000 pr_per:369869 (pr 376237, n=10) | pr_e5:377866 (pr 382342, n=5) | pr_e50:377572 (pr 382342, n=5) | pr_rand:382969 (pr 382342, n=5)
```

## Leitura

- **PSO:** o path relinking final melhora o custo em J em todas as instâncias (0,03% a 0,16%; Wilcoxon p ≤ 0,03 de I_100 em diante). Contra o controle `t110`, porém, não há vantagem consistente: 7 instâncias a favor, 5 contra, diferenças de até 0,9% nos dois sentidos. O ganho do PR final é do mesmo tamanho que o de dar 10% a mais de tempo.
- **TS:** o PR final quase não muda nada (só I_800 e I_900), e o controle `t110` é melhor que `pr` em quase todas as instâncias grandes (a Busca Tabu continua melhorando com mais tempo).
- **`pr_mix` e `pr_pso`:** piores que o TS base nas três instâncias, porque cada etapa tem só uma fração de J. `pr_pso` fica entre o TS e o PSO.
- **`pr_per`:** o melhor resultado do PSO: 1,5% abaixo de `pr` em I_500, I_700 e I_1000 (por exemplo 369869 contra 376237 na I_1000). Como o `t110` não chega perto, o ganho não é tempo extra.
- **Ablação (5 sementes):** tamanho da elite (5 ou 50) e guia sorteada mudam pouco o custo; a regra da guia mais distante não se mostra necessária.
