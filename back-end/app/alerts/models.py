import enum
from sqlalchemy import (
    Text,
    Column,
    Integer,
    String,
    Date,
    Boolean,
    ForeignKey,
    DateTime,
    Enum as SQLEnum,
    CheckConstraint,
    Index,
    func,
    text,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.core.database import Base
import app.alerts.enums as enumStatus

# -- Configurações de Alertas (Redesign Modular) -- #

class TipoPrazo(Base):
    """
    Catálogo das categorias/providências de prazos que podem disparar alertas (ex: QUALIFICACAO, DEFESA, DIPLOMA).
    """
    __tablename__ = "tipos_prazos"
    
    id_tipo_prazo = Column(Integer, primary_key=True, autoincrement=True)
    codigo_prazo = Column(String(50), unique=True, nullable=False)
    nome_prazo = Column(String(100), nullable=False)
    descricao = Column(String(255), nullable=True)

class GatilhoAlerta(Base):
    """
    Configurações específicas (N) de antecedência e mensagens para um (1) Tipo de Prazo.
    """
    __tablename__ = "gatilhos_alertas"
    
    id_gatilho = Column(Integer, primary_key=True, autoincrement=True)
    id_tipo_prazo = Column(Integer, ForeignKey("tipos_prazos.id_tipo_prazo"), nullable=False)
    dias_antecedencia = Column(Integer, nullable=False)
    mensagem_template = Column(Text, nullable=True)
    ativo = Column(Boolean, default=True)

class HistoricoAlertaEnviado(Base):
    """
    Registro histórico para evitar duplicidade (spam) e auditar os alertas enviados pelo sistema automatizado.
    """
    __tablename__ = "historico_alertas_enviados"
    
    id_historico_alerta = Column(Integer, primary_key=True, autoincrement=True)
    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), nullable=False)
    id_gatilho = Column(Integer, ForeignKey("gatilhos_alertas.id_gatilho"), nullable=False)
    data_envio = Column(DateTime, server_default=func.now())
    destinatario_email = Column(String(100), nullable=False)
    emails_cc = Column(Text, nullable=True)
    status_envio = Column(String(20), default="ENVIADO")
    # Texto efetivamente enviado (permite reenviar a mesma mensagem e auditar o conteúdo).
    assunto = Column(String(255), nullable=True)
    corpo_mensagem = Column(Text, nullable=True)

