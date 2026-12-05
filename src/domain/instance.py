"""Classe ``Instance``: dados de uma instância do CFLP com conflitos.

A classe e suas validações seguem o notebook que a professora disponibilizou no
Moodle (``docs/moodle/assignment/classe_instance_leitura_entrada.ipynb``). Os nomes dos
atributos foram mantidos para que o código continue reconhecível por quem conhece o
original. Os acréscimos são o nome da instância e algumas estruturas derivadas dos
conflitos, calculadas uma única vez no final do ``__init__`` e usadas pelos algoritmos.

Convenção de índices: no arquivo, os clientes dos pares conflitantes são
numerados a partir de 1. Dentro do código, clientes e facilidades são sempre
numerados a partir de 0.
"""

import numpy as np
from numpy.typing import NDArray


class Instance:
    """Instância do problema de localização de facilidades capacitadas com conflitos.

    Attributes:
        nome: identificador da instância (normalmente o nome do arquivo).
        J: número de facilidades candidatas.
        I: número de clientes.
        capacidades: vetor ``(J,)`` com a capacidade de cada facilidade.
        custos_fixos: vetor ``(J,)`` com o custo de abrir cada facilidade.
        demandas: vetor ``(I,)`` com a demanda de cada cliente.
        custos_transporte: matriz ``(I, J)``; ``custos_transporte[i, j]`` é o custo
            de enviar uma unidade da facilidade ``j`` ao cliente ``i``.
        n_conflitos: número de pares de clientes conflitantes.
        conflitos: ``conflitos[i]`` é o conjunto de clientes (base 0) em conflito com ``i``.
        pares_conflitantes_brutos: pares como aparecem no arquivo (base 1).
        pares_conflitantes_0based: os mesmos pares convertidos para base 0.
        conflitos_vetor: ``conflitos_vetor[i]`` são os clientes em conflito com ``i``,
            como vetor NumPy ordenado (para indexar matrizes, como ``B[conflitos_vetor[i], j]``).
        matriz_conflitos: matriz ``(I, I)`` de booleanos; ``True`` se os dois clientes conflitam.
        vizinhos_conflito: tabela ``(I, grau máximo)``; a linha ``i`` tem os clientes em
            conflito com ``i`` (em ordem crescente) e é completada com ``-1``. É a forma
            que as funções compiladas com numba conseguem ler.
        n_vizinhos_conflito: vetor ``(I,)``; quantos valores da linha ``i`` de
            ``vizinhos_conflito`` são válidos.
        razao_custo_capacidade: vetor ``(J,)`` com custo fixo / capacidade, o critério de
            abertura da gulosa e do reparo do decodificador do PSO.

    """

    def __init__(
        self,
        n_facilidades: int,
        n_clientes: int,
        capacidades: list[int],
        custos_fixos: list[int],
        demandas: list[int],
        custos_transporte: list[list[int]],
        n_conflitos: int,
        pares_conflitantes: list[list[int]] | None,
        nome: str = "instancia",
    ) -> None:
        """Valida os dados e monta a instância.

        Args:
            n_facilidades: número de facilidades (``Facilidades`` no arquivo).
            n_clientes: número de clientes (``Clientes``).
            capacidades: capacidade de cada facilidade (``Capacidades``).
            custos_fixos: custo fixo de cada facilidade (``CustosFixos``).
            demandas: demanda de cada cliente (``Demandas``).
            custos_transporte: matriz cliente × facilidade (``CustosTransporte``).
            n_conflitos: número de pares conflitantes (``Conflitos``).
            pares_conflitantes: pares de clientes em base 1 (``ParesConflitantes``).
            nome: identificador da instância.

        Raises:
            ValueError: se algum campo tiver tamanho, sinal ou valor inconsistente.

        """
        if not isinstance(n_facilidades, int) or n_facilidades <= 0:
            raise ValueError(f"Número de facilidades inválido: {n_facilidades}. Deve ser > 0.")
        if not isinstance(n_clientes, int) or n_clientes <= 0:
            raise ValueError(f"Número de clientes inválido: {n_clientes}. Deve ser > 0.")

        cap_arr = np.asarray(capacidades, dtype=np.int64)
        cfixo_arr = np.asarray(custos_fixos, dtype=np.int64)
        dem_arr = np.asarray(demandas, dtype=np.int64)

        if cap_arr.ndim != 1 or len(cap_arr) != n_facilidades:
            raise ValueError(f"Capacidades deve ter tamanho {n_facilidades}, mas recebeu {len(cap_arr)}.")
        if cfixo_arr.ndim != 1 or len(cfixo_arr) != n_facilidades:
            raise ValueError(f"CustosFixos deve ter tamanho {n_facilidades}, mas recebeu {len(cfixo_arr)}.")
        if dem_arr.ndim != 1 or len(dem_arr) != n_clientes:
            raise ValueError(f"Demandas deve ter tamanho {n_clientes}, mas recebeu {len(dem_arr)}.")

        if len(custos_transporte) != n_clientes:
            raise ValueError(
                f"CustosTransporte deve ter {n_clientes} linhas, mas recebeu {len(custos_transporte)}."
            )
        for idx, linha in enumerate(custos_transporte):
            if len(linha) != n_facilidades:
                raise ValueError(
                    f"Linha {idx + 1} de CustosTransporte deve ter {n_facilidades} colunas, "
                    f"mas recebeu {len(linha)}."
                )
        ctransp_arr = np.array(custos_transporte, dtype=np.int64)

        campos = [("Capacidades", cap_arr), ("CustosFixos", cfixo_arr),
                  ("Demandas", dem_arr), ("CustosTransporte", ctransp_arr)]
        for nome_campo, arr in campos:
            if np.any(arr < 0):
                raise ValueError(f"{nome_campo} não pode conter valores negativos.")
        if cap_arr.sum() < dem_arr.sum():
            raise ValueError(
                f"Capacidade total ({cap_arr.sum()}) é menor que a demanda total ({dem_arr.sum()})."
            )

        pares_list = list(pares_conflitantes) if pares_conflitantes is not None else []
        if len(pares_list) != n_conflitos:
            raise ValueError(
                f"Inconsistência: Conflitos = {n_conflitos}, mas ParesConflitantes possui "
                f"{len(pares_list)} par(es)."
            )

        self.nome = nome
        self.J = n_facilidades
        self.I = n_clientes
        self.capacidades = cap_arr
        self.custos_fixos = cfixo_arr
        self.demandas = dem_arr
        self.custos_transporte = ctransp_arr
        self.n_conflitos = n_conflitos
        self.conflitos: dict[int, set[int]] = {i: set() for i in range(self.I)}
        self.pares_conflitantes_brutos: list[list[int]] = []
        self.pares_conflitantes_0based: list[tuple[int, int]] = []

        for idx, par in enumerate(pares_list):
            if len(par) != 2:
                raise ValueError(f"Par conflitante na posição {idx + 1} deve ter 2 clientes, recebeu: {par}.")
            i1, i2 = int(par[0]), int(par[1])
            if not (1 <= i1 <= self.I) or not (1 <= i2 <= self.I):
                raise ValueError(f"Par conflitante ({i1}, {i2}) fora do intervalo de clientes [1, {self.I}].")
            if i1 == i2:
                raise ValueError(f"Auto-conflito inválido no par ({i1}, {i2}).")
            self.pares_conflitantes_brutos.append([i1, i2])
            u, v = i1 - 1, i2 - 1
            self.pares_conflitantes_0based.append((u, v))
            self.conflitos[u].add(v)
            self.conflitos[v].add(u)

        self._montar_estruturas_derivadas()

    def _montar_estruturas_derivadas(self) -> None:
        """Calcula, uma vez, as formas dos conflitos que os algoritmos consultam."""
        self.conflitos_vetor: list[NDArray[np.int64]] = []
        for i in range(self.I):
            self.conflitos_vetor.append(np.array(sorted(self.conflitos[i]), dtype=np.int64))

        self.matriz_conflitos = np.zeros((self.I, self.I), dtype=bool)
        for u, v in self.pares_conflitantes_0based:
            self.matriz_conflitos[u, v] = True
            self.matriz_conflitos[v, u] = True

        self.n_vizinhos_conflito = np.zeros(self.I, dtype=np.int64)
        for i in range(self.I):
            self.n_vizinhos_conflito[i] = len(self.conflitos_vetor[i])
        grau_maximo = max(1, int(np.max(self.n_vizinhos_conflito)))
        self.vizinhos_conflito = np.full((self.I, grau_maximo), -1, dtype=np.int64)
        for i in range(self.I):
            self.vizinhos_conflito[i, : self.n_vizinhos_conflito[i]] = self.conflitos_vetor[i]

        self.razao_custo_capacidade: NDArray[np.float64] = self.custos_fixos / self.capacidades

    @property
    def demanda_total(self) -> int:
        """Soma das demandas de todos os clientes."""
        return int(self.demandas.sum())

    @property
    def capacidade_total(self) -> int:
        """Soma das capacidades de todas as facilidades."""
        return int(self.capacidades.sum())

    def __repr__(self) -> str:
        return f"Instance({self.nome}: J={self.J} facilidades, I={self.I} clientes, {self.n_conflitos} conflitos)"
