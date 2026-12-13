from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    func,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.core.database import Base


# -- Login e Autorizações -- #

class Usuario(Base): 
    """
    Tabela de autenticação principal. Armazena credenciais de login, status da conta e metadados de acesso de cada usuário.
    """
    
    __tablename__ = "usuarios"

    id_usuario = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(100), unique=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    status_conta = Column(String(20), nullable=False, default="ATIVO")
    data_ultimo_login = Column(DateTime, nullable=True)
    data_criacao = Column(DateTime, server_default=func.now())

class UsuarioPerfil(Base):
    
    """
    Tabela intermediária associativa (N:N) que vincula cada usuário a um ou mais perfis de acesso (RBAC).
    """

    __tablename__ = "usuarios_perfis"
    
    id_usuario = Column(Integer, ForeignKey("usuarios.id_usuario"), primary_key=True)
    id_perfil = Column(Integer, ForeignKey("perfis.id_perfil"), primary_key=True)

class Perfil(Base):
    
    """
    Catálogo de papéis de acesso (ADMIN, SECRETARIA, COORDENACAO, DISCENTE) utilizados para controle de permissões no sistema (RBAC).
    """
    
    __tablename__ = "perfis"

    id_perfil = Column(Integer, primary_key=True, autoincrement=True)
    nome_perfil = Column(String(30), unique=True, nullable=False)
    descricao = Column(String(150), nullable=True)

# -- Tokens de Sessão -- #

class SessionRefreshToken(Base):
    
    """
    Controle e rastreamento de refresh tokens emitidos para persistência
    de sessões JWT ativas por usuário e dispositivo.
    """

    __tablename__ = "sessions_refresh_tokens"

    id_token = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id_usuario"), nullable=False)
    refresh_token = Column(String(512), unique=True, nullable=False)
    dispositivo_info = Column(String(255), nullable=True)
    data_expiracao = Column(DateTime, nullable=False)
    revogado = Column(Boolean, default=False)
