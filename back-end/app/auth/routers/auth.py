from datetime import datetime, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.core.database import get_db
import app.auth.repositories.user 
import app.auth.repositories.sessiontoken
import app.core.security


router = APIRouter(prefix="/auth", tags=["Autenticação"])


class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str


@router.post("/login")
def login(
    dados_login: UsuarioLogin,
    request: Request,
    db_connection: Session = Depends(get_db)
):
    usuario = app.auth.repositories.user.validar_usuario(
        db_connection,
        email=dados_login.email,
        senha=dados_login.senha
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos."
        )

    perfis = app.auth.repositories.user.obter_perfis_do_usuario(
        db_connection,
        usuario.id_usuario
    )

    dados_token = {
        "sub": usuario.email,
        "id_usuario": usuario.id_usuario,
        "perfis": perfis
    }

    access_token = app.core.security.criar_token_acesso(dados_token)
    refresh_token, data_expiracao = app.core.security.criar_refresh_token(dados_token)

    dispositivo = request.headers.get(
        "User-Agent",
        "Desconhecido"
    )

    app.auth.repositories.sessiontoken.salvar_refresh_token(
        db_connection,
        id_usuario=usuario.id_usuario,
        token=refresh_token,
        dispositivo=dispositivo,
        data_expiracao=data_expiracao
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "usuario": {
            "id_usuario": usuario.id_usuario,
            "email": usuario.email,
            "perfis": perfis
        }
    }


@router.post("/refresh")
def renovar_access_token(
    dados: RefreshTokenSchema,
    db_connection: Session = Depends(get_db)
):
    """Troca um refresh token válido (não revogado e não expirado) por um novo access token."""
    erro_401 = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Refresh token inválido, expirado ou revogado.",
    )

    try:
        payload = jwt.decode(dados.refresh_token, app.core.security.SECRET_KEY, algorithms=[app.core.security.ALGORITHM])
    except jwt.InvalidTokenError:
        raise erro_401

    if payload.get("type") != "refresh":
        raise erro_401

    registro = app.auth.repositories.sessiontoken.buscar_refresh_token(db_connection, dados.refresh_token)
    if registro is None or registro.revogado or registro.data_expiracao < datetime.now(timezone.utc).replace(tzinfo=None):
        raise erro_401

    usuario = app.auth.repositories.user.buscar_usuario_por_id(db_connection, registro.id_usuario)
    if usuario is None or usuario.status_conta != "ATIVO":
        raise erro_401

    perfis = app.auth.repositories.user.obter_perfis_do_usuario(db_connection, usuario.id_usuario)
    access_token = app.core.security.criar_token_acesso({
        "sub": usuario.email,
        "id_usuario": usuario.id_usuario,
        "perfis": perfis,
    })
    return {"access_token": access_token, "token_type": "bearer"}
