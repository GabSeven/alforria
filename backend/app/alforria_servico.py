from __future__ import annotations

import json
import threading
from contextlib import contextmanager
from pathlib import Path

from alforria import (
    AlforriaError,
    Horario,
    IdTurma,
    Matricula,
    Professor,
    RepositorioMemoria,
    Sessao,
    Turma,
)
from alforria.aplicacao.operacoes import TurmaJaAtribuidaError, TurmaSemProfessorError
from alforria.aplicacao.sessao import (
    ProfessorInexistenteError,
    ProfessorJaExisteError,
    TurmaInexistenteError,
    TurmaJaExisteError,
)
from alforria.dominio.turma import TurmaJaPossuiDonoError

from .dtos import NovaTurma, NovoProfessor
from .erros import ErroConflito, ErroEntradaInvalida, ErroNaoEncontrado, ErroServico

_TRADUCAO: list[tuple[type[AlforriaError], type[ErroServico]]] = [
    (ProfessorInexistenteError, ErroNaoEncontrado),
    (TurmaInexistenteError, ErroNaoEncontrado),
    (TurmaJaAtribuidaError, ErroConflito),
    (TurmaSemProfessorError, ErroConflito),
    (TurmaJaPossuiDonoError, ErroConflito),
    (ProfessorJaExisteError, ErroConflito),
    (TurmaJaExisteError, ErroConflito),
]

def carregar_servico(caminho: Path) -> AlforriaServico:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    
    professores: list[Professor] = []
    por_matricula: dict[str, Professor] = {}
    for p in dados.get("professores", []):
        prof = Professor(
            Matricula(str(p["matricula"])),
            p["nome_completo"],
            temporario=bool(p.get("temporario", False)),
        )
        professores.append(prof)
        por_matricula[str(prof.matricula)] = prof

    turmas: list[Turma] = []
    for t in dados.get("turmas", []):
        turma = Turma(
            IdTurma.from_str(t["id"]),
            horarios={Horario(dia, hora) for dia, hora in t.get("horarios", [])},
            ch=int(t.get("ch", 0)),
        )
        dono = t.get("professor")
        if dono:
            turma.atribuir_professor(por_matricula[str(dono)])
        turmas.append(turma)
    
    sessao = Sessao(RepositorioMemoria(professores, turmas))
    return AlforriaServico(sessao)

def turma_para_dict(turma: Turma) -> dict:
    return {
        "id": str(turma.id),
        "codigo": turma.id.codigo_disciplina,
        "numero": turma.id.numero_turma,
        "semestre": turma.semestre,
        "ch": turma.carga_horaria,
        "horarios": [{"dia":h.dia, "hora": h.hora} for h in turma.horarios],
        "professor": str(turma.professor.matricula) if turma.professor else None,
    }

def professor_para_dict(prof: Professor) -> dict:
    return {
        "matricula": str(prof.matricula),
        "nome": prof.nome_completo,
        "temporario": prof.temporario,
        "turmas": [str(t.id) for t in prof.turmas_atribuidas],
    }


@contextmanager
def traduzindo_erros():
    try:
        yield
    except ValueError as exc: 
        raise ErroEntradaInvalida(str(exc)) from exc
    except AlforriaError as exc:
        for origem, destino in _TRADUCAO:
            if isinstance(exc, origem):
                raise destino(str(exc)) from exc
        raise ErroServico(str(exc)) from exc

class AlforriaServico:
    def __init__(self, sessao: Sessao):
        # self.sessao = self._carregar()
        self._sessao = sessao
        self._lock = threading.RLock()
    
    def listar_professores(self):
        with self._lock:
            return [professor_para_dict(p) for p in self._sessao.listar_professores()]
    
    def criar_professor(self, dados: NovoProfessor) -> dict:
        with self._lock, traduzindo_erros():
            professor = self._sessao.criar_professor(
                dados.matricula,
                dados.nome_completo,
                temporario=dados.temporario
            )
            return professor_para_dict(professor)        
        
    def listar_turmas(self):
        with self._lock:
            return [turma_para_dict(t) for t in self._sessao.listar_turmas()]
    
    def criar_turma(self, dados: NovaTurma) -> dict:
        with self._lock, traduzindo_erros():
            turma = self._sessao.criar_turma(
                IdTurma(dados.codigo_disciplina, dados.numero_turma, dados.semestre),
                horarios={Horario(dia, hora) for dia, hora in dados.horarios},
                ch=dados.ch
            )
            return turma_para_dict(turma)
    
    def atribuir(self, turma_id: str, matricula: str) -> bool:
        with self._lock, traduzindo_erros():
            registro =  self._sessao.atribuir_turma(
                IdTurma.from_str(turma_id),
                Matricula(matricula)
            )
            return registro is not None
    
    def remover(self, turma_id: str) -> bool:
        with self._lock, traduzindo_erros():
            registro = self._sessao.remover_turma(IdTurma.from_str(turma_id))
            return registro is not None
    
    def mover(self, turma_id: str, matricula: str) -> bool:
        with self._lock, traduzindo_erros():
            registro =  self._sessao.mover_turma(
                IdTurma.from_str(turma_id),
                Matricula(matricula)
            )
            return registro is not None
    
    def desfazer(self) -> bool:
        with self._lock, traduzindo_erros():
            return self._sessao.desfazer() is not None
    
    def refazer(self) -> bool:
        with self._lock, traduzindo_erros():
            return self._sessao.refazer() is not None
    
    