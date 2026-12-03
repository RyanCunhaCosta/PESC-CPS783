r"""Troca parcial: troca de quantidades iguais entre dois clientes de duas facilidades.

Definição
---------
Variante do N2 em que, em vez das cargas inteiras, troca-se
$q = \min(x_{c_1 f_1}, x_{c_2 f_2})$ unidades de cada lado. As cargas das
duas facilidades não mudam, então a troca é sempre viável quanto à capacidade,
mesmo com as duas facilidades cheias.

Validade
--------
Como a troca pode ser parcial, um dos clientes pode continuar sendo atendido
pela facilidade de origem. Por isso, na checagem de conflito, $c_2$ só deixa
de contar em $f_2$ se sair de lá por inteiro ($x_{c_2 f_2} = q$), e o
mesmo vale para $c_1$ em $f_1$.

Variação de custo
-----------------
É a do N2 com $q_1 = q_2 = q$ (ver ``swap.py``):

    \Delta = q\,(c_{c_1 f_2} - c_{c_1 f_1} + c_{c_2 f_1} - c_{c_2 f_2})

Por que existe
--------------
Na toy, o PSO sem busca local para em 7962, a 0,4% do ótimo (7932). A diferença
está em trocar 2 unidades entre os clientes 2 e 8 nas facilidades F2 e F3, ambas
cheias: o N1 não consegue (não há capacidade livre) e o N2 também não (trocar as
cargas inteiras estoura a capacidade). Só a troca parcial faz esse movimento.
Ela é usada apenas pela busca local do PSO híbrido
(``src/heuristics/local_search``), não pela Busca Tabu, que mantém as
vizinhanças originais do Renan.
"""


def quantidade_troca_parcial(carga_c1_f1: int, carga_c2_f2: int) -> int:
    """Quantidade trocada na troca parcial: o menor dos dois envios."""
    return min(carga_c1_f1, carga_c2_f2)
