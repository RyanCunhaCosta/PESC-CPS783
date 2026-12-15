"""Execução das rodadas pendentes com barras de progresso, em série ou em paralelo.

Em um terminal, a barra principal (tqdm) anda em segundos de orçamento de tempo (J × fator de cada rodada), por isso
o tempo restante estimado já considera que as instâncias grandes demoram mais, e mostra a hora prevista de término.
Com mais de um processo, há também uma barra por processo, com a instância, a variante, a semente e o tempo já usado
da rodada. Cada rodada concluída escreve uma linha com o custo, as iterações e em que ponto do tempo a melhor
solução apareceu; sem terminal (por exemplo, redirecionando para um arquivo de log), só as linhas aparecem.
"""

import multiprocessing
import time
from collections.abc import Collection
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from datetime import datetime, timedelta
from pathlib import Path

from tqdm import tqdm

from src.experiments.run_records import RegistroRodada
from src.experiments.runner import executar_rodada, executar_rodada_avisando, orcamento_de_tempo

Rodada = tuple[str, str, int]
"""``(instância, variante, semente)``."""

FORMATO_BARRA = "{l_bar}{bar}| [{elapsed}<{remaining}]{postfix}"
"""Barra principal: rodadas concluídas, percentual, barra, tempo decorrido < restante e hora de término."""

FORMATO_BARRA_PROCESSO = "{desc} |{bar}| {n:.0f}/{total:.0f} s"
"""Barra de cada processo: o que ele está rodando e quanto do tempo da rodada já passou."""


def distribuir_vagas(vagas: dict[Rodada, int], ativas: Collection[Rodada], n: int) -> None:
    """Atribui a cada rodada ativa uma vaga (barra) de ``0`` a ``n - 1``, mantendo a vaga de quem continua rodando.

    Args:
        vagas: vaga de cada rodada; é atualizada: sai quem terminou, entra quem começou.
        ativas: rodadas em execução agora.
        n: número de vagas.

    """
    for chave in [c for c in vagas if c not in ativas]:
        del vagas[chave]
    livres = [v for v in range(n) if v not in vagas.values()]
    for chave in sorted(c for c in ativas if c not in vagas)[: len(livres)]:
        vagas[chave] = livres.pop(0)


class Progresso:
    """A barra principal e as linhas de cada rodada concluída."""

    def __init__(self, pendentes: list[Rodada], fator_tempo: float) -> None:
        """Calcula o orçamento de tempo de cada instância e abre a barra principal."""
        self.total = len(pendentes)
        self.inicio = time.perf_counter()
        self.orcamento = {inst: orcamento_de_tempo(inst, fator_tempo) for inst in {inst for inst, _, _ in pendentes}}
        self.concluido = 0.0  # orçamento de tempo das rodadas já concluídas
        self.feitas = 0
        self.barra = tqdm(
            total=sum(self.orcamento[inst] for inst, _, _ in pendentes),
            desc=f"rodadas 0/{self.total}",
            bar_format=FORMATO_BARRA,
            dynamic_ncols=True,
            disable=None,  # sem terminal (arquivo de log), só as linhas de cada rodada
        )

    def concluir(self, rodada: Rodada, registro: RegistroRodada, avancar: bool = True) -> None:
        """Conta a rodada e escreve a linha dela (em paralelo, a barra anda pelo laço, a cada segundo)."""
        self.feitas += 1
        self.concluido += self.orcamento[rodada[0]]
        self.barra.set_description_str(f"rodadas {self.feitas}/{self.total}")
        if avancar:
            self.avancar(self.concluido)
        inst, variante, semente = rodada
        status = "ok" if registro.viavel else "INVIÁVEL"
        ponto = ""
        if registro.tempo_limite:
            ponto = f", melhor aos {100 * registro.tempo_ate_melhor / registro.tempo_limite:.0f}% do tempo"
        tqdm.write(
            f"[{self.feitas}/{self.total}] {inst} {variante} semente {semente}: {registro.custo} ({status}), "
            f"{registro.iteracoes} iterações{ponto} - {time.perf_counter() - self.inicio:.0f} s decorridos"
        )

    def avancar(self, feito: float) -> None:
        """Leva a barra principal a ``feito`` segundos de orçamento e escreve a hora prevista de término."""
        barra = self.barra
        barra.update(max(0.0, feito - barra.n))
        if barra.n > 0 and barra.total is not None:
            restante = (barra.total - barra.n) * (time.perf_counter() - self.inicio) / barra.n
            barra.set_postfix_str(f"término ~{datetime.now() + timedelta(seconds=restante):%d/%m %H:%M}")
        barra.refresh()


def executar_pendentes(pendentes: list[Rodada], fator_tempo: float, diretorio: Path, processos: int) -> None:
    """Executa as rodadas e grava cada uma em ``diretorio``, mostrando o progresso.

    Args:
        pendentes: rodadas a executar.
        fator_tempo: multiplica o limite de J segundos.
        diretorio: pasta das rodadas.
        processos: rodadas em paralelo (1 = em série).

    """
    progresso = Progresso(pendentes, fator_tempo)
    with progresso.barra:
        if processos <= 1:
            for inst, variante, s in pendentes:
                registro = executar_rodada(inst, variante, s, fator_tempo, diretorio)
                progresso.concluir((inst, variante, s), registro)
        else:
            _executar_em_paralelo(pendentes, fator_tempo, diretorio, processos, progresso)


def _executar_em_paralelo(
    pendentes: list[Rodada], fator_tempo: float, diretorio: Path, processos: int, progresso: Progresso
) -> None:
    """Cada rodada vira uma tarefa; os resultados chegam na ordem em que terminam."""
    with multiprocessing.Manager() as gerente, ProcessPoolExecutor(max_workers=processos) as executor:
        ativas = gerente.dict()  # rodada -> instante de início, preenchido pelos processos
        barras = [
            tqdm(
                total=1,
                desc=f"processo {v + 1}: livre",
                bar_format=FORMATO_BARRA_PROCESSO,
                position=v + 1,
                leave=False,
                dynamic_ncols=True,
                disable=None,
            )
            for v in range(processos)
        ]
        vagas: dict[Rodada, int] = {}
        rodada_da_tarefa: dict[Future[RegistroRodada], Rodada] = {}
        for inst, variante, s in pendentes:
            tarefa = executor.submit(executar_rodada_avisando, ativas, inst, variante, s, fator_tempo, diretorio)
            rodada_da_tarefa[tarefa] = (inst, variante, s)
        abertas = set(rodada_da_tarefa)
        while abertas:
            prontas, abertas = wait(abertas, timeout=1.0, return_when=FIRST_COMPLETED)
            for tarefa in prontas:
                progresso.concluir(rodada_da_tarefa[tarefa], tarefa.result(), avancar=False)
            _atualizar_barras(barras, vagas, dict(ativas), progresso)
        for b in barras:
            b.close()


def _atualizar_barras(
    barras: list[tqdm], vagas: dict[Rodada, int], ativas: dict[Rodada, float], progresso: Progresso
) -> None:
    """Atualiza a barra de cada processo e a principal (a cada segundo, para o tempo andar sem rodada nova)."""
    distribuir_vagas(vagas, ativas, len(barras))
    agora = time.time()
    orcamento = progresso.orcamento
    por_vaga = {v: c for c, v in vagas.items()}
    for v, b in enumerate(barras):
        chave = por_vaga.get(v)
        if chave is None:
            b.set_description_str(f"processo {v + 1}: livre")
            b.reset(total=1)
        else:
            inst, variante, semente = chave
            b.set_description_str(f"processo {v + 1}: {inst} {variante} s{semente}")
            b.total = orcamento[inst]
            b.n = min(agora - ativas[chave], orcamento[inst])
        b.refresh()
    # a barra principal conta também o tempo já usado pelas rodadas em andamento: a previsão aparece desde o início
    parcial = sum(min(agora - t, orcamento[c[0]]) for c, t in ativas.items())
    progresso.avancar(progresso.concluido + parcial)
