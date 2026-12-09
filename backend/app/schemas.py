from pydantic import BaseModel, Field


class ProfessorRequisicao(BaseModel):
    matricula: str = Field(min_length=1)
    nome_completo: str = Field(min_length=1)
    temporario: bool = False
    
class HorarioRequisicao(BaseModel):
    dia: int = Field(ge=2, le=7)
    hora: int = Field(ge=1, le=16)
    
class TurmaRequisicao(BaseModel):
    codigo_disciplina: str = Field(min_length=1)
    numero_turma: str = Field(min_length=1)
    semestre: int = Field(ge=1, le=2)
    horarios: list[HorarioRequisicao] = []
    ch: int = Field(default=0, ge=0)
    
class ProfessorResposta(BaseModel):
    matricula: str
    nome: str
    temporario: bool
    turmas: list[str]

class TurmaResposta(BaseModel):
    id: str
    codigo: str
    numero: str
    semestre: int
    ch: int
    horarios: list
    professor: str | None
