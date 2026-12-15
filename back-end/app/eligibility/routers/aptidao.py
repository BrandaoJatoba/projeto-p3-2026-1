from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.people.models import Estudante 
from app.eligibility.services.aptidao_service import calcular_aptidao_defesa 
from app.eligibility.schemas import StatusDefesaResponse
from app.core.security import autorizar

from app.core.config import PERFIS_GESTAO

router = APIRouter(prefix="/aptidao", tags=["Aptidão para Defesa"])

@router.get("/estudante/{id_estudante}", response_model=StatusDefesaResponse)
def verificar_aptidao_defesa(
    id_estudante: int, 
    usuario=Depends(autorizar(PERFIS_GESTAO)),
    db: Session = Depends(get_db)
):
    # 1. Verifica se o estudante existe (opcional, mas recomendado)
    estudante = db.query(Estudante).filter(Estudante.id_estudante == id_estudante).first()
    if not estudante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Estudante não encontrado."
        )

    # 2. Chama o serviço passando a sessão da base de dados e o ID
    resultado_aptidao = calcular_aptidao_defesa(db=db, id_estudante=id_estudante)

    # 3. Retorna o resultado (o FastAPI converte automaticamente para o schema)
    return resultado_aptidao