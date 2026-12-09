from pydantic import BaseModel, Field


class ProfessorEntrada(BaseModel):
    matricula: str = Field(min_length=1)
    nome_completo: str = Field(min_length=1)
    temporario: bool = False
    
class HorarioEntrada(BaseModel):
    dia: int = Field(ge=2, le=7)
    hora: int = Field(ge=1, le=16)
    
class TurmaEntrada(BaseModel):
    codigo_disciplina: str = Field(min_length=1)
    numero_turma: str = Field(min_length=1)
    semestre: int = Field(ge=1, le=2)
    horarios: list[HorarioEntrada] = []
    ch: int = Field(default=0, ge=0)