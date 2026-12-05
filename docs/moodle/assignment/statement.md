# Trabalho Computacional — CPS783 (2026/3)

Transcrito das páginas da seção "TRABALHO COMPUTACIONAL" do Moodle em 2026-11-22.

## Grupos e seus temas

| Grupo | MHs |
|---|---|
| Guilherme Bassous e Nathalia Tavares | GRASP, ACO |
| Jessica Souza e Victória Oliveira | ILS + SA, GA |
| Felipe Relvas e Vanius Farias | TS, GA |
| Guilherme Fraga e Pedro Felipe | ILS, GA |
| Bruno Oliveira e Rafael Sampaio | GRASP, PSO |
| Diego Freitas e Letícia Rodrigues | VNS + VND, ACO |
| Isadora Tebaldi e Luciana Aqua | GRASP, GA |
| **Renan Barbosa e Ryan Costa** | **TS, PSO** |
| Gean Lucas e Paulo Yamagishi | ALNS, ACO |
| Claudio Ferreira, Fernanda Dettogni | ALNS, ACO |
| Eduardo Martins e Henrique Colonese | VNS + VND, PSO |

## O problema: Localização de Facilidades Capacitadas considerando Conflitos

O problema clássico de Localização de Facilidades Capacitadas (CFLP) consiste em selecionar facilidades a serem abertas/construídas para atender clientes. As restrições referem-se aos clientes, cuja demanda deve ser integralmente atendida, e à capacidade das facilidades, que não pode ser excedida.

Consideraremos a versão de **múltiplas fontes**, na qual cada cliente pode ser atendido por mais de uma facilidade. A função objetivo, a ser minimizada, é a soma dos custos fixos de abertura das facilidades e dos custos variáveis de transporte (cliente, facilidade).

A este problema adiciona-se a restrição de que certos pares de clientes **não podem ser atendidos pela mesma facilidade** (clientes com demandas conflitantes, por exemplo componentes químicos que devem ficar longe um do outro).

**Dados.** J é o conjunto de facilidades; cada j ∈ J tem `Capacidade_j` e `CustoFixo_j`. I é o conjunto de clientes; cada i tem `Demanda_i`, que deve ser totalmente atendida por uma ou mais facilidades. `CustoTransporte_{ij}` é o custo unitário de transportar da facilidade j para o cliente i. `ParesConflitantes` é o conjunto de pares (i1, i2) que não podem ser atendidos pela mesma facilidade.

**Variáveis de decisão.**
- x_{ij} inteiras não negativas: quantidade transportada da facilidade j para o cliente i;
- y_j binárias: 1 se a facilidade j é aberta, 0 caso contrário.

**Formulação.**

```
Min  Σ_{j∈J} CustoFixo_j · y_j + Σ_{i∈I, j∈J} CustoTransporte_{ij} · x_{ij}
s.a. Σ_{j∈J} x_{ij} = Demanda_i                    ∀ i ∈ I
     Σ_{i∈I} x_{ij} ≤ Capacidade_j · y_j           ∀ j ∈ J
     x_{ij} = 0 OU x_{kj} = 0                      ∀ (i,k) em conflito, ∀ j
     y_j ∈ {0,1}                                   ∀ j
     0 ≤ x_{ij} ∈ Z+ ≤ d_i                         ∀ i, j
```

Todos os valores de entrada são inteiros não negativos.

Instância de exemplo: [`toy.txt`](../../../data/inputs/toy.txt). Classe `Instance` e leitura do arquivo: [`classe_instance_leitura_entrada.ipynb`](classe_instance_leitura_entrada.ipynb).

## Geração de solução inicial viável gulosa

O algoritmo abre facilidades, uma a uma, até que a soma das capacidades abertas seja maior ou igual à demanda total.

1. **Escolha da facilidade a abrir:** a de melhor razão CustoFixo/Capacidade (mais barata por unidade de capacidade).
2. **Verificar se posso/devo atender o cliente i com a facilidade aberta j:**
   - o cliente i ainda tem demanda não atendida?
   - a facilidade j ainda tem capacidade sobrando?
   - **conflito:** i não pode ter conflito com nenhum cliente já atendido por j.
3. **Alocação:** enviar de j para i o valor min{demanda não atendida de i, capacidade residual de j}.
