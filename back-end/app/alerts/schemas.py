from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

import app.alerts.enums as enumStatus


# ==========================================
# SCHEMAS DE TIPO DE PRAZO
# ==========================================

class TipoPrazoBase(BaseModel):
    codigo_prazo: str = Field(..., max_length=50, examples=["QUALIFICACAO"])
    nome_prazo: str = Field(..., max_length=100, examples=["Exame de Qualificação"])
    descricao: Optional[str] = Field(
        None, max_length=255, examples=["Prazo para apresentação da qualificação"]
    )


class TipoPrazoCreate(TipoPrazoBase):
    pass


class TipoPrazoUpdate(BaseModel):
    codigo_prazo: Optional[str] = Field(None, max_length=50)
    nome_prazo: Optional[str] = Field(None, max_length=100)
    descricao: Optional[str] = Field(None, max_length=255)


class TipoPrazoResponse(TipoPrazoBase):
    id_tipo_prazo: int

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# SCHEMAS DE GATILHO DE ALERTA
# ==========================================

class GatilhoAlertaBase(BaseModel):
    id_tipo_prazo: int = Field(..., examples=[1])
    dias_antecedencia: int = Field(..., ge=0, examples=[30])
    mensagem_template: Optional[str] = Field(
        None, examples=["Atenção: o prazo {situacao_prazo} (data limite: {data_limite})."]
    )
    ativo: bool = Field(default=True)


class GatilhoAlertaCreate(GatilhoAlertaBase):
    pass


class GatilhoAlertaUpdate(BaseModel):
    dias_antecedencia: Optional[int] = Field(None, ge=0)
    mensagem_template: Optional[str] = None
    ativo: Optional[bool] = None


class GatilhoAlertaResponse(GatilhoAlertaBase):
    id_gatilho: int

    model_config = ConfigDict(from_attributes=True)


# ==========================================
# SCHEMAS DE HISTÓRICO DE ALERTAS ENVIADOS
# ==========================================

class HistoricoAlertaEnviadoCreate(BaseModel):
    id_estudante: int = Field(..., gt=0)
    id_gatilho: int = Field(..., gt=0)
    destinatario_email: Optional[EmailStr] = None
    emails_cc: Optional[str] = None
    status_envio: enumStatus.StatusEnvioAlerta = Field(
        default=enumStatus.StatusEnvioAlerta.ENVIADO
    )


class HistoricoAlertaEnviadoUpdate(BaseModel):
    destinatario_email: Optional[EmailStr] = None
    emails_cc: Optional[str] = None
    status_envio: Optional[enumStatus.StatusEnvioAlerta] = None
    data_envio: Optional[datetime] = None


class HistoricoAlertaEnviadoResponse(BaseModel):
    id_historico_alerta: int
    id_estudante: int
    id_gatilho: int
    data_envio: datetime
    destinatario_email: str
    emails_cc: Optional[str] = None
    status_envio: enumStatus.StatusEnvioAlerta
    assunto: Optional[str] = None
    corpo_mensagem: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class HistoricoAlertaPaginado(BaseModel):
    total: int
    skip: int
    limit: int
    itens: List[HistoricoAlertaEnviadoResponse]


class HistoricoAlertaDetalhado(HistoricoAlertaEnviadoResponse):
    """Registro do histórico enriquecido para a tela de auditoria."""
    nome_discente: str
    matricula: str
    nome_prazo: str


class HistoricoAlertaDetalhadoPaginado(BaseModel):
    total: int
    skip: int
    limit: int
    itens: List[HistoricoAlertaDetalhado]


# ==========================================
# SCHEMAS DE DISPARO DE ALERTAS
# ==========================================

class AjusteCcDisparo(BaseModel):
    """Ajustes opcionais da Secretaria nos destinatários em cópia (CC)."""
    cc_adicionais: Optional[List[EmailStr]] = Field(
        None, description="E-mails extras em cópia, além dos orientadores."
    )
    ignorar_cc_ids: Optional[List[int]] = Field(
        None,
        description="id_professor dos orientadores/coorientadores que NÃO vão em cópia.",
    )


class DisparoIndividualRequest(AjusteCcDisparo):
    id_estudante: int = Field(..., gt=0)
    id_gatilho: int = Field(..., gt=0)
    assunto: str = Field(..., min_length=1, max_length=255)
    corpo_mensagem: str = Field(..., min_length=1)
    email_destino: Optional[EmailStr] = Field(
        None, description="Sobrescreve o e-mail do discente (padrão: Estudante.email)."
    )


class ItemDisparoLote(AjusteCcDisparo):
    id_estudante: int = Field(..., gt=0)
    id_gatilho: int = Field(..., gt=0)
    assunto: Optional[str] = Field(None, max_length=255)
    corpo_mensagem: Optional[str] = None


class DisparoLoteRequest(BaseModel):
    itens: List[ItemDisparoLote] = Field(..., min_length=1)
    template_global_override: Optional[str] = Field(
        None,
        description=(
            "Texto usado no lugar do template do gatilho para os itens que não "
            "trazem assunto/corpo próprios."
        ),
    )


class ItemDisparoRecusado(BaseModel):
    id_estudante: int
    id_gatilho: int
    motivo: str


class DisparoLoteResponse(BaseModel):
    status: str = "PROCESSANDO"
    itens_aceitos: int
    recusados: List[ItemDisparoRecusado]


# ==========================================
# SCHEMAS DO MOTOR DE ALERTAS (PENDENTES)
# ==========================================

class OrientadorAlerta(BaseModel):
    id_professor: int
    nome_professor: str
    email: Optional[str] = None
    tipo_orientacao: str


class AlertaPendenteResponse(BaseModel):
    id_estudante: int
    nome_discente: str
    matricula: str
    email: str
    eh_bolsista: bool
    id_gatilho: int
    dias_antecedencia: int
    id_tipo_prazo: int
    codigo_prazo: str
    nome_prazo: str
    data_limite: date
    dias_restantes: int
    urgencia: str  # CRITICO | ATENCAO | PREVENTIVO
    orientadores: List[OrientadorAlerta]
    orientador_sem_email: bool


# ==========================================
# SCHEMAS DE MINUTAS DE E-MAIL
# ==========================================

class MinutaItemRequest(BaseModel):
    """Um alerta pendente selecionado na tela (par aluno + gatilho)."""
    id_estudante: int = Field(..., gt=0)
    id_gatilho: int = Field(..., gt=0)


class MinutaPreviewRequest(BaseModel):
    itens: List[MinutaItemRequest] = Field(..., min_length=1)
    template_customizado: Optional[str] = Field(
        None,
        description="Texto para testar no lugar do template do gatilho (vale para todos os itens).",
    )


class MinutaResponse(BaseModel):
    id_estudante: int
    id_gatilho: int
    nome_discente: str
    destinatario: Optional[str] = None
    cc: List[str]
    assunto: str
    corpo: str
    avisos: List[str]
    destinatarios_cc: List[OrientadorAlerta] = []
    corpo_html: str


class MinutaIgnorada(BaseModel):
    id_estudante: int
    id_gatilho: int
    motivo: str


class MinutaPreviewResponse(BaseModel):
    minutas: List[MinutaResponse]
    ignorados: List[MinutaIgnorada]
