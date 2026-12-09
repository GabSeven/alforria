from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NovoProfessor:
    matricula: str
    nome_completo: str
    temporario: bool = False


@dataclass(frozen=True, slots=True)
class NovaTurma:
    codigo_disciplina: str
    numero_turma: str
    semestre: int
    horarios: tuple[tuple[int, int], ...] = ()
    ch: int = 0
