# Referências

Artigos e material da disciplina usados no trabalho. Os PDFs não ficam no repositório (são de terceiros); a coluna
**Arquivo local** dá o nome com que cada um foi guardado em `docs/articles/`, para quem tiver a cópia.

## Metaheurísticas e componentes usados no código

| Referência | Onde é usada | Arquivo local |
|---|---|---|
| Glover, F. (1986). Future paths for integer programming and links to artificial intelligence. *Computers & Operations Research*, 13(5), 533-549. | Busca Tabu | |
| Glover, F.; Laguna, M. (1997). *Tabu Search*. Kluwer. | Busca Tabu | |
| Kennedy, J.; Eberhart, R. (1995). Particle swarm optimization. *Proc. IEEE ICNN*, 1942-1948. | PSO | |
| Kennedy, J.; Eberhart, R. (1997). A discrete binary version of the particle swarm algorithm. *Proc. IEEE SMC*, 4104-4108. | PSO binário (`bin_vel`) | `A_discrete_binary_version_of_the_particle_swarm_algorithm.pdf` |
| Shi, Y.; Eberhart, R. (1998). A modified particle swarm optimizer. *Proc. IEEE ICEC*, 69-73. | inércia do PSO | |
| Bean, J. C. (1994). Genetic algorithms and random keys for sequencing and optimization. *ORSA Journal on Computing*, 6(2), 154-160. | chaves aleatórias (decodificador) | |
| Jakubcová, M.; Máca, P.; Pech, P. (2014). A comparison of selected modifications of the particle swarm optimization algorithm. *Journal of Applied Mathematics*, 2014, 293087. DOI: [10.1155/2014/293087](https://doi.org/10.1155/2014/293087). | perfis de inércia (`w_*`) | `A Comparison of Selected Modifications of the Particle Swarm.pdf` |
| Jordehi, A. R.; Jasni, J. (2015). Particle swarm optimisation for discrete optimisation problems: a review. *Artificial Intelligence Review*, 43, 243-258. DOI: [10.1007/s10462-012-9373-8](https://doi.org/10.1007/s10462-012-9373-8). | PSO binário (`bin_vel`) | `Particle swarm optimisation for discrete optimisation.pdf` |
| Lai, C.-M.; Chiu, C.-C.; Liu, W.-C.; Yeh, W.-C. (2019). A novel nondominated sorting simplified swarm optimization for multi-stage capacitated facility location problems with multiple quantitative and qualitative objectives. *Applied Soft Computing*, 84, 105684. DOI: [10.1016/j.asoc.2019.105684](https://doi.org/10.1016/j.asoc.2019.105684). | ordem por custo (`ord_cost`) | `A novel nondominated sorting simplified swarm optimization.pdf` |
| Al-Arbo, A. A.; Al-Arbo, Y. (2026). Adaptive random-key particle swarm optimization with DC-closure local search for a two-stage fixed-charge transportation benchmark. *International Journal of Intelligent Engineering and Systems*, 19(4). DOI: [10.22266/ijies2026.0430.51](https://doi.org/10.22266/ijies2026.0430.51). | fechamento (`close`), coeficientes variáveis (`coef_lin`), reinício (`restart`) | `Adaptive Random-key Particle Swarm Optimization with DC-closure LocalSearch for a Two-stage Fixed-charge Transportation Benchmar.pdf` |
| Glover, F. (1998). A template for scatter search and path relinking. *Artificial Evolution (AE 1997)*, LNCS 1363, Springer, 1-51. | relink nas aberturas (`relink`) | `path relinking 97.pdf` |
| Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. *Control and Cybernetics*, 29(3), 653-684. | path relinking (`relink`, `pr`) | `path relinking.pdf` |

## Sobre o problema (CFLP com conflitos)

| Referência | Arquivo local |
|---|---|
| Maia, M. R. H. et al. (2023). Metaheuristic techniques for the capacitated facility location problem with customer incompatibilities. *Soft Computing*, 27, 4685-4698. DOI: [10.1007/s00500-022-07600-z](https://doi.org/10.1007/s00500-022-07600-z). | `Metaheuristic techniques for the capacitated facility.pdf` |
| Ceschia, S. et al. (2024). Multi-neighborhood simulated annealing for the capacitated facility location problem with customer incompatibilities. *Computers & Industrial Engineering*, 188, 109858. DOI: [10.1016/j.cie.2023.109858](https://doi.org/10.1016/j.cie.2023.109858). | `Multi-neighborhood simulated annealing.pdf` |
| Jamalian, A.; Salahi, M. (2020). Combined single-source and multi-source capacitated facility location problems with data envelopment analysis. *Mathematical Problems in Engineering*, 2020, 8827195. DOI: [10.1155/2020/8827195](https://doi.org/10.1155/2020/8827195). | `Mathematical Problems in Engineering - 2020 - Jamalian - Combined Single‐Source and Multi‐source Capacitated Facility.pdf` |
| Guner, A. R.; Sevkli, M. (2008). A discrete particle swarm optimization algorithm for uncapacitated facility location problem. *Journal of Artificial Evolution and Applications*, 2008, 861512. DOI: [10.1155/2008/861512](https://doi.org/10.1155/2008/861512). | `Journal of Artificial Evolution and Applications - 2008 - Guner - A Discrete Particle Swarm Optimization Algorithm for.pdf` |
| Sevkli, M.; Guner, A. R. (2006). A continuous particle swarm optimization algorithm for uncapacitated facility location problem. *Ant Colony Optimization and Swarm Intelligence (ANTS 2006)*, LNCS 4150, Springer. | `A_continuous_particle_swarm_optimization.pdf` |

## Leituras de apoio (PSO e tratamento de restrições)

| Referência | Arquivo local |
|---|---|
| Venter, G.; Sobieszczanski-Sobieski, J. (2002). Particle swarm optimization. AIAA paper 2002-1235. | `particle swarm optimization.pdf` |
| Shami, T. M. et al. (2022). Particle swarm optimization: a comprehensive survey. *IEEE Access*, 10. DOI: [10.1109/ACCESS.2022.3142859](https://doi.org/10.1109/ACCESS.2022.3142859). | `Particle_Swarm_Optimization_A_Comprehensive_Survey.pdf` |
| Fajr, R.; Bouroumi, A. (2020). An improved particle swarm optimization algorithm for global multidimensional optimization. *Journal of Intelligent Systems*, 29(1), 127-142. DOI: [10.1515/jisys-2017-0104](https://doi.org/10.1515/jisys-2017-0104). | `An Improved Particle Swarm Optimization.pdf` |
| Lagaros, N. D.; Kournoutos, M.; Kallioras, N. A.; Nordas, A. N. (2023). Constraint handling techniques for metaheuristics: a state-of-the-art review and new variants. *Optimization and Engineering*, 24, 2251-2298. DOI: [10.1007/s11081-022-09782-9](https://doi.org/10.1007/s11081-022-09782-9). | `Constraint handling techniques for metaheuristics.pdf` |
| Rahimi, I. et al. (2023). A review on constraint handling techniques for population-based algorithms: from single-objective to multi-objective optimization. *Archives of Computational Methods in Engineering*, 30, 2181-2209. DOI: [10.1007/s11831-022-09859-9](https://doi.org/10.1007/s11831-022-09859-9). | `A Review on Constraint Handling Techniques.pdf` |
| Blum, C.; Roli, A. (2003). Metaheuristics in combinatorial optimization: overview and conceptual comparison. *ACM Computing Surveys*, 35(3), 268-308. | leitura da disciplina (tema 3) |

## Material da disciplina

Os slides (`docs/moodle/lectures/`) e as leituras (`docs/moodle/readings/`) estão no Moodle da disciplina; a lista
por tema está em [`moodle/moodle.md`](moodle/moodle.md). O código cita os slides pelo tema (por exemplo, o PSO segue os
slides 13 a 18 do tema 10).
