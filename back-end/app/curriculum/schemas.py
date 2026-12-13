from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
import app.curriculum.enums as enumStatus
    
# ==========================================
# SCHEMAS DE DISCIPLINA
# ==========================================

class DisciplinaBase(BaseModel):
    """Atributos comuns partilhados entre schemas de disciplina."""
    codigo_disciplina: str = Field(
        ..., 
        max_length=20, 
        description="Código identificador da disciplina (ex: PPGI 001)",
        examples=["PPGI 001"]
    )
    nome_disciplina: str = Field(
        ..., 
        max_length=150,  # Aumentado para corresponder ao modelo da Base de Dados
        description="Nome da disciplina",
        examples=["Teoria da Computação"]
    )
    grupo_disciplina: enumStatus.GrupoPesquisa = Field(
        ..., 
        description="Grupo de pesquisa ao qual a disciplina pertence (ex: GRUPO 1)"
    )
    natureza_disciplina: enumStatus.NaturezaDisciplina = Field(
        ...,
        description="Natureza da disciplina (ex: BASICAS, ELETIVAS, TOPICOS_ESPECIAIS)"
    )
    creditos: int = Field(
        ..., 
        gt=0, 
        description="Quantidade de créditos (deve ser maior que zero)",
        examples=[4]
    )
    eh_obrigatoria: bool = Field(
        default=False,
        description="Indica se a disciplina é obrigatória"
    )

class DisciplinaCreate(DisciplinaBase):
    """Schema para criação de disciplina (dados enviados no corpo do POST)."""
    pass

class DisciplinaUpdate(BaseModel):
    """Schema para atualização parcial de disciplina (dados do PATCH/PUT)."""
    codigo_disciplina: Optional[str] = Field(None, max_length=20)
    nome_disciplina: Optional[str] = Field(None, max_length=150)
    grupo_disciplina: Optional[enumStatus.GrupoPesquisa] = None
    natureza_disciplina: Optional[enumStatus.NaturezaDisciplina] = None
    creditos: Optional[int] = Field(None, gt=0)
    eh_obrigatoria: Optional[bool] = None

class DisciplinaResponse(DisciplinaBase):
    """Schema de resposta retornado pela API para o cliente (inclui o ID)."""
    id_disciplina: int

    model_config = ConfigDict(from_attributes=True)

