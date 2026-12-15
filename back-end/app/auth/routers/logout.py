from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.repositories.sessiontoken import revogar_refresh_token
from app.auth.schemas import LogoutRequest, MensagemResponse
from app.core.database import get_db
from app.core.security import obter_usuario_atual

router = APIRouter(tags=["Log Out"])


@router.post("/logout", response_model=MensagemResponse)
def logout(
    dados_logout: LogoutRequest,  # refresh_token via JSON no corpo da requisição
    usuario=Depends(obter_usuario_atual),  # exige o Access Token (Authorization: Bearer ...)
    db_connection: Session = Depends(get_db),
):
    """
    Encerra a sessão do usuário.
    O frontend deve enviar o Refresh Token no corpo e o Access Token no header.
    """
    sucesso = revogar_refresh_token(db_connection, token=dados_logout.refresh_token)

    if not sucesso:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token inválido, não encontrado ou já revogado.",
        )

    return MensagemResponse(message="Logout realizado com sucesso.")
