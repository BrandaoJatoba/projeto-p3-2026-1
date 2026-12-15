from typing import List

from pydantic import BaseModel, EmailStr


# ==========================================
# ENTRADA
# ==========================================

class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


# ==========================================
# SAÍDA
# ==========================================

class UsuarioResumo(BaseModel):
    id_usuario: int
    email: str
    perfis: List[str]


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    usuario: UsuarioResumo


class RefreshResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MensagemResponse(BaseModel):
    message: str
