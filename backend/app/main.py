from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from .alforria_servico import AlforriaServico, carregar_servico
from .dtos import NovaTurma, NovoProfessor
from .erros import ErroConflito, ErroEntradaInvalida, ErroNaoEncontrado, ErroServico
from .schemas import (
    ProfessorRequisicao,
    ProfessorResposta,
    TurmaRequisicao,
    TurmaResposta,
)

CAMINHO = Path(__file__).resolve().parent / "data" / "instancia.json"
FRONTEND = Path(__file__).resolve().parents[2] / "frontend"

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.servico = carregar_servico(CAMINHO)
    yield
    
app = FastAPI(lifespan=lifespan)

def get_servico(request: Request):
    return request.app.state.servico

_STATUS: list[tuple[type[ErroServico], int]] = [
    (ErroNaoEncontrado, 404),
    (ErroConflito, 409),
    (ErroEntradaInvalida, 400)
]


@app.exception_handler(ErroServico)
def tratar_erro_servico(_request: Request, exc: ErroServico) -> JSONResponse:
    status = next((code for tipo, code in _STATUS if isinstance(exc, tipo)), 400)
    return JSONResponse(status_code=status, content={"detail": str(exc)})



ServicoDep = Annotated[AlforriaServico, Depends(get_servico)]

@app.get("/api/professores",  response_model=list[ProfessorResposta])
def listar_professores(servico: ServicoDep) -> list[ProfessorResposta]:
   return servico.listar_professores()

@app.post("/api/professores", status_code=201, response_model=ProfessorResposta)
def criar_professor(corpo: ProfessorRequisicao, servico: ServicoDep) -> ProfessorResposta:
    return servico.criar_professor(
        NovoProfessor(
            matricula=corpo.matricula,
            nome_completo=corpo.nome_completo,
            temporario=corpo.temporario,
        )
    )

@app.get("/api/turmas", response_model=list[TurmaResposta])
def listar_turmas(servico: ServicoDep) -> list[TurmaResposta]:
   return servico.listar_turmas()

# @app.post("/api/turmas/{turma_id}/atribuir")
# def atribuir(turma_id: str, matricula: str, servico: ServicoDep):
#     return servico.atribuir(turma_id, matricula)    

@app.post("/api/turmas", status_code=201, response_model=TurmaResposta)
def criar_turma(corpo: TurmaRequisicao, servico: ServicoDep) -> TurmaResposta:
    return servico.criar_turma(
        NovaTurma(
            codigo_disciplina=corpo.codigo_disciplina,
            numero_turma=corpo.numero_turma,
            semestre=corpo.semestre,
            horarios=tuple((h.dia, h.hora) for h in corpo.horarios),
            ch=corpo.ch,
        )
    )

app.frontend("/", directory=str(FRONTEND))
