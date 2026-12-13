from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field
from typing import Optional, List
import app.people.enums as enumStatus
from app.milestones.schemas import DissertacaoResponse, QualificacaoResponse, DefesaResponse


# ==========================================
# Schemas para Orientação (N:N)
# ==========================================

class ProfessorResumo(BaseModel):
    id_professor: int
    nome_professor: str
    email: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class EstudanteOrientadorBase(BaseModel):
    id_professor: int = Field(..., gt=0)
    tipo_orientacao: enumStatus.TipoOrientacao = Field(
        default=enumStatus.TipoOrientacao.ORIENTADOR
    )


class EstudanteOrientadorCreate(EstudanteOrientadorBase):
    pass


class EstudanteOrientadorUpdate(BaseModel):
    tipo_orientacao: enumStatus.TipoOrientacao


class EstudanteOrientadorResponse(EstudanteOrientadorBase):
    id_estudante: int
    professor: Optional[ProfessorResumo] = None

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# Schemas para Estudante
# ==========================================

class EstudanteBase(BaseModel):
    matricula: str = Field(..., min_length=1, max_length=20)
    nome_discente: str = Field(..., min_length=1, max_length=100)
    status_atual: enumStatus.StatusEstudanteEnum = Field(
        default=enumStatus.StatusEstudanteEnum.ATIVO
    )
    id_semestre: int = Field(..., gt=0)
    eh_bolsista: bool = False
    prazo_conclusao_sigaa: Optional[date] = None
    email: Optional[EmailStr] = None


class EstudanteCreate(EstudanteBase):
    id_orientador: Optional[int] = Field(None, gt=0)
    orientacoes: Optional[List[EstudanteOrientadorCreate]] = None


class EstudanteUpdate(BaseModel):
    matricula: Optional[str] = Field(None, min_length=1, max_length=20)
    nome_discente: Optional[str] = Field(None, min_length=1, max_length=100)
    status_atual: Optional[enumStatus.StatusEstudanteEnum] = None
    id_semestre: Optional[int] = Field(None, gt=0)
    eh_bolsista: Optional[bool] = None
    prazo_conclusao_sigaa: Optional[date] = None
    email: Optional[EmailStr] = None
    id_orientador: Optional[int] = None
    orientacoes: Optional[List[EstudanteOrientadorCreate]] = None


class EstudanteResponse(BaseModel):
    id_estudante: int
    matricula: str
    nome_discente: str
    status_atual: enumStatus.StatusEstudanteEnum
    id_semestre: int
    eh_bolsista: bool
    prazo_conclusao_sigaa: Optional[date] = None
    email: Optional[str] = None
    orientacoes: List[EstudanteOrientadorResponse] = []

    @computed_field
    @property
    def id_orientador(self) -> Optional[int]:
        for vinculo in self.orientacoes:
            if vinculo.tipo_orientacao == enumStatus.TipoOrientacao.ORIENTADOR:
                return vinculo.id_professor
        return None

    model_config = ConfigDict(from_attributes=True)


class EstudanteDetalhado(EstudanteResponse):
    dissertacao: Optional[DissertacaoResponse] = None
    qualificacao: Optional[QualificacaoResponse] = None
    defesa: Optional[DefesaResponse] = None


class EstudantePaginado(BaseModel):
    total: int
    skip: int
    limit: int
    itens: List[EstudanteResponse]


# Aliases de compatibilidade caso algum módulo ainda importe os nomes anteriores
EstudanteCriacao = EstudanteCreate
EstudanteAtualizacao = EstudanteUpdate
EstudanteResposta = EstudanteResponse


# ==========================
# SCHEMA DE PROFESSOR
# ==========================
class ProfessorCriacao(BaseModel):
    nome_professor: str = Field(..., min_length=2, max_length=100)
    email: Optional[EmailStr] = None

class ProfessorAtualizacao(BaseModel):
    nome_professor: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None

class ProfessorResposta(BaseModel):
    id_professor: int
    nome_professor: str
    email: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class ProfessorDetalhado(ProfessorResposta):
    """Perfil completo do professor, incluindo os estudantes orientados."""
    estudantes_orientados: list[EstudanteResponse] = []
