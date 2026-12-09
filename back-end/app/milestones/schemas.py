from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator, computed_field
from typing import Optional, List
import db.enumStatus as enumStatus

# ==========================================
# SCHEMAS DE ESTÁGIO DOCÊNCIA
# ==========================================

class EstagioDocenciaBase(BaseModel):
    """Atributos comuns do estágio docência."""
    id_estudante: int = Field(..., description="ID do estudante")
    id_professor_supervisor: int = Field(..., description="ID do professor supervisor")
    id_disciplina: int = Field(..., description="ID da disciplina")
    id_semestre: int = Field(..., description="ID do semestre letivo")
    status_proposta: Optional[enumStatus.StatusPropostaEstagio] = Field(
        default=enumStatus.StatusPropostaEstagio.PENDENTE,
        description="Status da proposta de estágio"
    )
    data_entrega_proposta: Optional[date] = Field(
        default=None, 
        description="Data em que a proposta foi entregue"
    )
    status_relatorio: Optional[enumStatus.StatusRelatorioEstagio] = Field(
        default=enumStatus.StatusRelatorioEstagio.PENDENTE,
        description="Status do relatório de estágio"
    )
    data_entrega_relatorio: Optional[date] = Field(
        default=None, 
        description="Data em que o relatório foi entregue"
    )


class EstagioDocenciaCreate(EstagioDocenciaBase):
    """Schema para cadastro de um novo estágio docência (POST)."""
    pass


class EstagioDocenciaUpdate(BaseModel):
    """Schema para atualização parcial de dados do estágio (PATCH/PUT)."""
    id_estudante: Optional[int] = None
    id_professor_supervisor: Optional[int] = None
    id_disciplina: Optional[int] = None
    id_semestre: Optional[int] = None
    status_proposta: Optional[enumStatus.StatusPropostaEstagio] = None
    data_entrega_proposta: Optional[date] = None
    status_relatorio: Optional[enumStatus.StatusRelatorioEstagio] = None
    data_entrega_relatorio: Optional[date] = None


class EstagioDocenciaResponse(EstagioDocenciaBase):
    """Schema de resposta retornado pela API (contém a chave primária)."""
    id_estagio: int

    model_config = ConfigDict(from_attributes=True)

# ==========================================
# SCHEMAS DE PROFICIÊNCIA
# ==========================================

class ProficienciaBase(BaseModel):
    """Atributos comuns da proficiência."""
    id_estudante: int = Field(..., description="ID do estudante")
    status_certificado: enumStatus.StatusCertificadoProficiencia = Field(..., description="Status do certificado")
    data_entrega_certificado: Optional[date] = Field(None, description="Data de entrega do certificado")
    consolidada_sigaa: bool = Field(default=False, description="Indica se a proficiência está consolidada no SIGAA")

class ProficienciaCreate(ProficienciaBase):
    """Schema para cadastro de uma nova proficiência (POST)."""
    pass

class ProficienciaUpdate(BaseModel):
    """Schema para atualização parcial de dados da proficiência (PATCH/PUT)."""
    id_estudante: Optional[int] = None
    status_certificado: Optional[enumStatus.StatusCertificadoProficiencia] = None
    data_entrega_certificado: Optional[date] = None
    consolidada_sigaa: Optional[bool] = None

class ProficienciaResponse(ProficienciaBase):
    """Schema de resposta retornado pela API (contém a chave primária)."""
    id_proficiencia: int
    model_config = ConfigDict(from_attributes=True)

# ==========================================
# SCHEMAS DE SUBMISSÕES DE ARTIGOS
# ==========================================

class SubmissaoArtigoBase(BaseModel):
    """Atributos base da submissão de artigo."""
    titulo : str = Field(..., max_length=270, description="Título do artigo")
    id_estudante : int = Field(..., description="ID do estudante")
    status_comprovante : enumStatus.StatusComprovanteArtigo = Field(..., description="Status do comprovante de submissão do artigo")
    data_entrega : Optional[date] = Field(None, description="Data de entrega do comprovante")
    qualis : Optional[enumStatus.QualisArtigo] = Field(None, description="Qualis do periódico ou conferência")
    tipo : enumStatus.TipoArtigo = Field(..., description="Tipo do artigo (ex: CONFERENCIA, PERIODICO, CAPITULO_LIVRO)")
    status_validacao_colegiado : enumStatus.StatusValidacaoColegiadoArtigo = Field(..., description="Status de validação do colegiado")

class SubmissaoArtigoCreate(SubmissaoArtigoBase):
    """Schema para cadastro de uma nova submissão de artigo (POST)."""
    pass

class SubmissaoArtigoUpdate(BaseModel):
    """Schema para atualização parcial de dados da submissão de artigo (PATCH/PUT)."""
    titulo: Optional[str] = Field(None, max_length=270)
    id_estudante: Optional[int] = None
    status_comprovante: Optional[enumStatus.StatusComprovanteArtigo] = None
    data_entrega: Optional[date] = None
    qualis: Optional[enumStatus.QualisArtigo] = Field(None, description="Qualis do periódico ou conferência")
    tipo: Optional[enumStatus.TipoArtigo] = None
    status_validacao_colegiado: Optional[enumStatus.StatusValidacaoColegiadoArtigo] = None

class SubmissaoArtigoResponse(SubmissaoArtigoBase):
    """Schema de resposta retornado pela API (contém a chave primária)."""
    id_artigo: int

    model_config = ConfigDict(from_attributes=True)

# ==========================================
# SCHEMAS DE HISTÓRICO DE DISCIPLINAS
# ==========================================

class HistoricoDisciplinaBase(BaseModel):
    """Atributos base do histórico de disciplina."""
    id_estudante: int = Field(..., description="ID do estudante")
    id_disciplina: int = Field(..., description="ID da disciplina")
    id_semestre: int = Field(..., description="ID do semestre letivo")
    conceito: Optional[enumStatus.ConceitoHistorico] = Field(
        default=None, 
        description="Conceito obtido pelo discente (A, B, C, D)"
    )
    status_disciplina: Optional[enumStatus.StatusDisciplina] = Field(
        default=enumStatus.StatusDisciplina.PENDENTE,
        description="Status do histórico na disciplina"
    )
  


class HistoricoDisciplinaCreate(HistoricoDisciplinaBase):
    """Schema para matrícula/registro inicial em uma disciplina (POST)."""
    pass


class HistoricoDisciplinaUpdate(BaseModel):
    """Schema para atualização de conceito, status ou créditos (PATCH/PUT)."""
    id_estudante: Optional[int] = None
    id_disciplina: Optional[int] = None
    id_semestre: Optional[int] = None
    conceito: Optional[enumStatus.ConceitoHistorico] = None
    status_disciplina: Optional[enumStatus.StatusDisciplina] = None


class HistoricoDisciplinaResponse(HistoricoDisciplinaBase):
    """Schema de resposta retornado pela API (contém a chave primária id_historico)."""
    id_historico: int

    model_config = ConfigDict(from_attributes=True)

# ==========================================
# SCHEMAS DE DISSERTAÇÃO
# ==========================================

class DissertacaoBase(BaseModel):
    """Atributos comuns da dissertação."""
    id_estudante: int = Field(..., description="ID do estudante")
    titulo: Optional[str] = Field(None, max_length=255, description="Título da dissertação")
    data_inicio: date = Field(..., description="Data de início da dissertação")


class DissertacaoCreate(DissertacaoBase):
    """Schema para cadastro de uma nova dissertação (POST)."""
    pass

class DissertacaoUpdate(BaseModel):
    """Schema para atualização parcial de dados da dissertação (PATCH/PUT)."""
    id_estudante: Optional[int] = None
    titulo: Optional[str] = Field(None, max_length=255)
    data_inicio : Optional[date] = None

class DissertacaoResponse(DissertacaoBase):
    """Schema de resposta retornado pela API (contém a chave primária id_dissertacao)."""
    id_dissertacao: int
    
    model_config = ConfigDict(from_attributes=True)

    @field_validator('titulo', mode='before')
    @classmethod
    def substituir_titulo_nulo(cls, v):
        return v if v is not None else "A definir"
    
# ==========================================
# SCHEMAS DE QUALIFICAÇÃO
# ==========================================

class QualificacaoBase(BaseModel):
    """Atributos comuns da qualificação."""
    id_dissertacao: int = Field(..., description="ID da dissertação")
    prazo_maximo_qualificacao: date = Field(..., description="Prazo máximo para a qualificação")
    status_qualificacao: enumStatus.StatusQualificacao = Field(
        default=enumStatus.StatusQualificacao.PENDENTE,
        description="Status atual da qualificação"
    )
    tentativa: int = Field(default=1, description="Número de tentativas realizadas para a qualificação")
    data_realizacao: Optional[date] = Field(None, description="Data da qualificação")
    
class QualificacaoCreate(QualificacaoBase):
    """Schema para cadastro de uma nova qualificação (POST)."""
    pass    

class QualificacaoUpdate(BaseModel):
    """Schema para atualização parcial de dados da qualificação (PATCH/PUT)."""
    id_dissertacao: Optional[int] = None
    prazo_maximo_qualificacao: Optional[date] = None
    status_qualificacao: Optional[enumStatus.StatusQualificacao] = None
    tentativa: Optional[int] = None
    data_realizacao: Optional[date] = None

class QualificacaoResponse(QualificacaoBase):
    """Schema de resposta retornado pela API (contém a chave primária id_qualificacao)."""
    id_qualificacao: int

    model_config = ConfigDict(from_attributes=True)

# ==========================================
# SCHEMAS DE DEFESA
# ==========================================

def _validar_intervalo_homologacao_defesa(
    data_solicitacao: Optional[date],
    data_realizacao: Optional[date],
) -> None:
    if data_solicitacao and data_realizacao:
        if data_realizacao < data_solicitacao:
            raise ValueError(
                "A data de realização da defesa não pode ser anterior à data de solicitação da banca."
            )
        if (data_realizacao - data_solicitacao).days > 30:
            raise ValueError(
                "Conforme o Art. 37, VI do Regimento, a defesa deve ocorrer no máximo 30 dias após a solicitação de homologação da banca."
            )


class DefesaBase(BaseModel):
    """Atributos Comuns da Defesa"""
    
    # PK e FK
    id_dissertacao: int = Field(..., description="ID da dissertação")
    
    # --- Fase 1: Homologação da Banca ---
    data_solicitacao_banca: Optional[date] = Field(None, description="Data de solicitação da banca")
    status_homologacao_banca: Optional[enumStatus.StatusHomologacaoBanca] = Field(
        default=enumStatus.StatusHomologacaoBanca.PENDENTE,
        description="Status da homologação da banca"
    )
    
    # --- Fase 2: Realização e Conceito da Defesa ---
    prazo_maximo_defesa: date = Field(..., description="Prazo máximo para a defesa")
    data_realizacao: Optional[date] = Field(None, description="Data de realização da defesa")
    status_defesa: Optional[enumStatus.StatusDefesa] = Field(
        default=enumStatus.StatusDefesa.PENDENTE,
        description="Status da defesa"
    )
    conceito_defesa: Optional[enumStatus.ConceitoDefesa] = Field(
        None, 
        description="Conceito obtido na defesa (Aprovado, Aprovado Condicionalmente ou Reprovado)"
    )
    prazo_versao_final: Optional[date] = Field(None, description="Prazo para entrega da versão final da dissertação")
    
    # --- Fase 3: Processo de Diploma ---
    prazo_limite_processo_diploma: Optional[date] = Field(None, description="Prazo máximo para o processo de diploma")
    status_processo_diploma: Optional[enumStatus.StatusProcessoDiploma] = Field(
        default=enumStatus.StatusProcessoDiploma.PENDENTE,
        description="Status do processo de diploma"
    )


class DefesaCreate(DefesaBase):
    """Schema para cadastro de uma nova defesa (POST)."""

    @model_validator(mode="after")
    def validar_datas_banca(self):
        _validar_intervalo_homologacao_defesa(
            self.data_solicitacao_banca, 
            self.data_realizacao
        )
        return self


class DefesaUpdate(BaseModel):
    """Schema para atualização parcial de dados da defesa (PATCH/PUT)."""
    id_dissertacao: Optional[int] = None
    data_solicitacao_banca: Optional[date] = None
    status_homologacao_banca: Optional[enumStatus.StatusHomologacaoBanca] = None
    prazo_maximo_defesa: Optional[date] = None
    data_realizacao: Optional[date] = None
    status_defesa: Optional[enumStatus.StatusDefesa] = None
    conceito_defesa: Optional[enumStatus.ConceitoDefesa] = None
    prazo_versao_final: Optional[date] = None
    prazo_limite_processo_diploma: Optional[date] = None
    status_processo_diploma: Optional[enumStatus.StatusProcessoDiploma] = None

    @model_validator(mode="after")
    def validar_datas_banca(self):
        _validar_intervalo_homologacao_defesa(
            self.data_solicitacao_banca, 
            self.data_realizacao
        )
        return self


class DefesaResponse(DefesaBase):
    """Schema de resposta retornado pela API (contém a chave primária id_defesa)."""
    id_defesa: int

    model_config = ConfigDict(from_attributes=True)

# ===========================================
# SCHEMAS DE PRORROGAÇÃO 
# ===========================================

class ProrrogacaoBase(BaseModel):
    """Atributos comuns da prorrogação."""
    id_estudante: int = Field(..., description="ID do estudante")
    tipo_prazo : enumStatus.TipoPrazoProrrogacao = Field(
        ...,
        description="Tipo de prazo da prorrogação"
    )
    quantidade_meses: int = Field(..., gt=0, le=6, description="Quantidade de meses da prorrogação")
    data_pedido: date = Field(..., description="Data do pedido de prorrogação")
    resultado_pedido: Optional[enumStatus.ResultadoPedidoProrrogacao] = Field(
        default=None,
        description="Resultado do pedido de prorrogação"
    )

class ProrrogacaoCreate(ProrrogacaoBase):
    """Schema para cadastro de uma nova prorrogação (POST)."""
    pass

class ProrrogacaoUpdate(BaseModel):
    """Schema para atualização parcial de dados da prorrogação (PATCH/PUT)."""
    id_estudante: Optional[int] = None
    tipo_prazo: Optional[enumStatus.TipoPrazoProrrogacao] = None
    quantidade_meses: Optional[int] = Field(None, gt=0, le=6)
    data_pedido: Optional[date] = None
    resultado_pedido: Optional[enumStatus.ResultadoPedidoProrrogacao] = None

class ProrrogacaoResponse(ProrrogacaoBase):
    """Schema de resposta retornado pela API (contém a chave primária id_prorrogacao)."""
    id_prorrogacao: int

    model_config = ConfigDict(from_attributes=True)
