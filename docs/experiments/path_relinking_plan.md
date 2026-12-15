# Plano: variantes com Path Relinking (PR)

Origem: conversa com o Renan (2026-12-09) e o documento `Pseudocodigo_Path_Relinking.docx`. Este arquivo é um plano de
trabalho, não resultado. Prioridade combinada: **PR vem antes de mais partículas no PSO**.

## 1. O que rodar

| Variante | Base (baseline) | Diferença | Instâncias | Rodadas |
|---|---|---|---|---|
| `G-TS-n2flex-<token>` | `G-TS-n2flex` | PR depois do prazo J, com até J/10 extra | I_500, I_700, I_1000 | 1 por instância (a variante é determinística) |
| `G-PSO-YP-w_9to4_lin-<token>` | `G-PSO-YP-w_9to4_lin` (30 partículas, sem busca local) | idem | I_500, I_700, I_1000 | 10 sementes por instância |
| `G-PSO-YP-w_9to4_lin-p100` | `G-PSO-YP-w_9to4_lin` | 100 partículas | as 13 | 10 sementes (já rodada, ver tabela) |

`<token>` ainda precisa ser decidido (ver pendência 1). O `p50` ficou pronto antes da decisão do Renan de descartá-lo:
os dados existem, falta decidir se entram no relatório.

Tempo total estimado do PR, em CPU: PSO 10 × (500 + 700 + 1000) × 1,1 ≈ 24.200 s; TS ≈ 2.420 s. Com 4 processos em
paralelo, cerca de 2 h (a rodada mais longa tem 1.100 s). Com 6 processos, cerca de 1,5 h, mas com mais risco de
distorcer o tempo (ver seção 4).

## 2. Implementação (passos, em ordem)

1. **Módulo novo `src/heuristics/relinking/`**, um arquivo por responsabilidade (padrão do repositório, ~150
   linhas): `elite.py` (lista elite, capacidade 20, sem clones), `selection.py` (inicial e guia), `moves.py` (N1_R e
   N2_R), `relinking.py` (laço com o relógio de J/10; na v1.1, `allocation_space/` e `after_search.py`). O `src/heuristics/relinking/opening_space.py` atual trabalha só no vetor `y`
   e é a outra técnica (H12); **não reaproveitar**, para não misturar as duas.
2. **Gancho no TS e no PSO:** chamar `atualizar_elite` quando o melhor custo conhecido melhora (a elite começa só com a
   gulosa). Ao fim do prazo J, chamar o PR. Parâmetro novo opcional (`path_relinking: bool`, padrão `False`), para as
   variantes existentes ficarem idênticas.
3. **Resultado com dois valores:** guardar o melhor custo ao fim de J (`best_mh`) e o melhor depois do PR
   (`best_pr`), mais o tempo gasto no PR. Sem isso não dá para medir o ganho do PR (é o que o pseudocódigo pede, seção 9).
4. **Duas variantes novas** em `src/experiments/variants/`, copiadas das bases, com `H18` (hipótese do PR) em
   `hypotheses.md`, token na taxonomia e no teste `EXTRAS`.
5. **Testes:** (a) N1_R e N2_R só geram vizinhos viáveis e com `DIF_ABSOLUTA` estritamente menor; (b) o PR nunca
   devolve custo maior que o da inicial; (c) com elite de 1 solução devolve a inicial; (d) respeita o prazo J/10;
   (e) o TS e o PSO sem PR dão resultado idêntico ao atual (parada por iterações).
6. **Piloto curto** na I_500 antes da campanha: confirmar tempo por iteração do PR e que o prazo é respeitado.

## 3. Pontos do pseudocódigo que o Renan precisa confirmar ou que a implementação precisa resolver

1. **Nome/token.** O token `relink` já existe e designa o outro relinking (H12). Os pedidos do Renan falam em
   `G-TS-n2flex-PR` e `G-PSO-YP-PR`. Proposta: token `pr` (extras em ordem alfabética: `G-TS-n2flex-pr`) e manter
   `relink` só nas variantes antigas, que provavelmente serão removidas na limpeza.
2. **Custo da enumeração.** Como escrito (todo c, f1, f2; N2_R com todo par de clientes e de facilidades), a I_1000
   teria bilhões de combinações por iteração. Só valem posições em que `corrente ≠ guia`; é preciso enumerar só
   essas diferenças (listas de "acima" e "abaixo" por cliente). Isso não muda o resultado, só a velocidade.
3. **Avaliação por delta.** `CUSTO` e `VIÁVEL` recalculados do zero por vizinho custam O(J·C). Usar o delta, como
   o TS já faz, e checar viabilidade só no que mudou.
4. **Prazo dentro da geração de vizinhos.** O pseudocódigo confere o tempo só no início de cada iteração; na I_1000 uma
   única iteração pode passar muito de J/10. Conferir também durante a geração e, se estourar, encerrar com a melhor
   solução do caminho.
5. **Elite pouco diversa.** Como só entra solução que melhora o melhor conhecido e a lista guarda as 20 últimas, ela
   tende a ficar com soluções parecidas (a gulosa, normalmente a pior, é a primeira a sair). A guia pode ficar perto
   da inicial e o PR render pouco. Não é erro: é o que o Renan especificou. Vale registrar quantas soluções a elite
   tinha e a `DIF_ABSOLUTA` da guia, para explicar um eventual ganho nulo.
6. **Tempo total 1,1 J.** O resto do protocolo compara tudo em J. A comparação justa é `best_mh` (em J) contra
   `best_pr` (em 1,1 J) na mesma rodada. A tabela do PR deve dizer isso e não misturar com as variantes sem PR.
7. **Instâncias.** O Renan pediu I_500, I_700 e I_1000 (as "3 maiores" na fala dele são essas, não I_800 a I_1000).
   Confirmar.

## 4. Como rodar (quando chegar a hora)

- Antes: nada pesado aberto. O Renan viu que a carga da máquina muda o G-TS "determinístico" quando o limite é de
  tempo; por isso usar **no máximo 4 processos** e não mexer no computador durante a campanha.
- Piloto na I_500, depois a campanha:

```powershell
uv run cflp-run --variants G-TS-n2flex-pr G-PSO-YP-w_9to4_lin-pr --instances I_500 I_700 I_1000 --processes 4
```

  (os nomes finais dependem da pendência 1)
- Depois: `uv run cflp-table`, conferir, commit e push.

## 5. Outros pendentes da conversa (fora do PR)

- **Limpeza:** remover o que nenhum dos dois entendeu (o Renan citou o `relink`); manter as variantes "de histórico"
  e dizer no README que não são as finais.
- **Relatório:** entrega dia 18/12. Precisa explicar (a) a variação do desvio padrão do G-TS nas I_400 a I_800 (carga
  do computador com limite de tempo), (b) com e sem busca local, (c) 30 contra 100 partículas, (d) o PR.
- **Apresentação:** o Renan mandou a última versão e vai cortar a parte expositiva; essa versão não veio anexada aqui.
- **Reunião:** o Ryan ficou de confirmar horário para hoje (10/12); sem resposta registrada.
- **PSO p50:** decidir se entra no relatório.
