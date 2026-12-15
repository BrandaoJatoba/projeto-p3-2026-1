from typing import List, Optional

from pydantic import BaseModel, Field

from app.people.enums import StatusEstudanteEnum


# ==========================================
# SCHEMAS DE IMPORTAÇÃO DE DISCENTES (SIGAA / CSV)
# ==========================================

class DiscenteImportacaoNovo(BaseModel):
    """Linha válida do CSV, apta para cadastro."""
    linha: int = Field(..., description="Número da linha no arquivo (cabeçalho = 1)")
    matricula: str = Field(..., min_length=1, max_length=20)
    nome: str = Field(..., min_length=1, max_length=100)
    status_atual: StatusEstudanteEnum


class DiscenteImportacaoJaCadastrado(BaseModel):
    """Matrícula do CSV que já existe no sistema (somente conferência)."""
    linha: int
    matricula: str
    nome_csv: str
    nome_sistema: str
    status_csv: StatusEstudanteEnum


class DiscenteImportacaoErro(BaseModel):
    """Linha rejeitada. matricula/nome podem ser None se a própria linha não os trouxe."""
    linha: int
    matricula: Optional[str] = None
    nome: Optional[str] = None
    motivo_erro: str


class ImportacaoDiscentePreviewResponse(BaseModel):
    codificacao_detectada: str
    delimitador_detectado: str
    total_linhas_lidas: int
    total_novos: int
    total_ja_cadastrados: int
    total_com_erro: int
    novos: List[DiscenteImportacaoNovo]
    ja_cadastrados: List[DiscenteImportacaoJaCadastrado]
    com_erro: List[DiscenteImportacaoErro]


class ImportacaoConfirmarRequest(BaseModel):
    id_semestre: int
    itens: List[DiscenteImportacaoNovo]


class ErroExecucaoImportacao(BaseModel):
    matricula: str
    motivo_erro: str


class ImportacaoConfirmarResponse(BaseModel):
    inseridos: int
    ignorados_ja_existentes: int
    erros_execucao: List[ErroExecucaoImportacao]
