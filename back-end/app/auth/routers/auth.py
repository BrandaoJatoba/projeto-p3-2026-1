from datetime import datetime, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.auth.enums import StatusContaUsuario
from app.auth.repositories import sessiontoken as sessiontoken_repo
from app.auth.repositories import user as user_repo
from app.auth.schemas import (
    LoginResponse,
    RefreshResponse,
    RefreshTokenSchema,
    UsuarioLogin,
    UsuarioResumo,
)
from app.core.config import ALGORITHM, SECRET_KEY
from app.core.database import get_db
from app.core.security import criar_refresh_token, criar_token_acesso

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=LoginResponse)
def login(
    dados_login: UsuarioLogin,
    request: Request,
    db_connection: Session = Depends(get_db),
):
    usuario = user_repo.validar_usuario(
        db_connection,
        email=dados_login.email,
        senha=dados_login.senha,
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos.",
        )

    perfis = user_repo.obter_perfis_do_usuario(db_connection, usuario.id_usuario)

    dados_token = {
        "sub": usuario.email,
        "id_usuario": usuario.id_usuario,
        "perfis": perfis,
    }

    access_token = criar_token_acesso(dados_token)
    refresh_token, data_expiracao = criar_refresh_token(dados_token)

    dispositivo = request.headers.get("User-Agent", "Desconhecido")

    sessiontoken_repo.salvar_refresh_token(
        db_connection,
        id_usuario=usuario.id_usuario,
        token=refresh_token,
        dispositivo=dispositivo,
        data_expiracao=data_expiracao,
    )

    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        usuario=UsuarioResumo(
            id_usuario=usuario.id_usuario,
            email=usuario.email,
            perfis=perfis,
        ),
    )


@router.post("/refresh", response_model=RefreshResponse)
def renovar_access_token(
    dados: RefreshTokenSchema,
    db_connection: Session = Depends(get_db),
):
    """Troca um refresh token válido (não revogado e não expirado) por um novo access token."""
    erro_401 = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Refresh token inválido, expirado ou revogado.",
    )

    try:
        payload = jwt.decode(dados.refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise erro_401

    if payload.get("type") != "refresh":
        raise erro_401

    registro = sessiontoken_repo.buscar_refresh_token(db_connection, dados.refresh_token)
    if (
        registro is None
        or registro.revogado
        or registro.data_expiracao < datetime.now(timezone.utc).replace(tzinfo=None)
    ):
        raise erro_401

    usuario = user_repo.buscar_usuario_por_id(db_connection, registro.id_usuario)
    if usuario is None or usuario.status_conta != StatusContaUsuario.ATIVO.value:
        raise erro_401

    perfis = user_repo.obter_perfis_do_usuario(db_connection, usuario.id_usuario)
    access_token = criar_token_acesso({
        "sub": usuario.email,
        "id_usuario": usuario.id_usuario,
        "perfis": perfis,
    })
    return RefreshResponse(access_token=access_token)
