"""
Rotas de Importação de Discentes (/importacao).

- preview: lê o CSV do SIGAA e classifica as linhas (não grava nada).
- confirmar: cadastra os itens aprovados, um por um, sem derrubar o lote
  quando uma matrícula já existe ou dá erro.
"""
from typing import List

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.people.repositories import student as crud_estudante
from app.calendar.repositories import semester as crud_semestre
from app.automation.schemas import (
    ImportacaoDiscentePreviewResponse,
    ImportacaoConfirmarRequest,
    ImportacaoConfirmarResponse,
    ErroExecucaoImportacao,
)
from app.core.security import autorizar
from app.automation.importacao_discentes_service import (
    gerar_preview_importacao,
    ArquivoImportacaoInvalido,
)
from app.milestones.services.prazos_service import recalcular_prazos_estudante


router = APIRouter(prefix="/importacao", tags=["Importação"])

PERFIS_GESTAO = ["SECRETARIA", "COORDENACAO", "ADMIN"]


def _buscar_semestre_valido(db_connection: Session, id_semestre: int):
    """Mesmo padrão de rotas/estudante.py: 404 se não existe, 422 sem data_inicio_real."""
    semestre = crud_semestre.buscar_semestre_por_id(db_connection, id_semestre)
    if semestre is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Semestre letivo não encontrado.",
        )
    if semestre.data_inicio_real is None:
        raise HTTPException(
            status_code=422,
            detail=(
                f"O semestre {semestre.codigo_semestre} não tem data_inicio_real "
                "cadastrada; não é possível calcular os prazos regimentais."
            ),
        )
    return semestre


# --------------------------------------------------------------------------
# POST /importacao/discentes-basico/preview — análise do CSV (sem gravar)
# --------------------------------------------------------------------------
@router.post(
    "/discentes-basico/preview",
    response_model=ImportacaoDiscentePreviewResponse,
)
async def pre_visualizar_discentes(
    arquivo: UploadFile = File(...),
    id_semestre: int = Form(...),
    db_connection: Session = Depends(get_db),
    usuario=Depends(autorizar(PERFIS_GESTAO)),
):
    # 1. Só aceita .csv
    if not (arquivo.filename or "").lower().endswith(".csv"):
        raise HTTPException(
            status_code=422,
            detail="Envie um arquivo .csv exportado do SIGAA.",
        )

    # 2. Semestre precisa existir e ter data_inicio_real
    _buscar_semestre_valido(db_connection, id_semestre)

    # 3. Parsing e classificação (serviço do João)
    conteudo = await arquivo.read()
    try:
        return gerar_preview_importacao(db_connection, conteudo)
    except ArquivoImportacaoInvalido as e:
        raise HTTPException(status_code=422, detail=str(e))


# --------------------------------------------------------------------------
# POST /importacao/discentes-basico/confirmar — gravação em lote
# --------------------------------------------------------------------------
@router.post(
    "/discentes-basico/confirmar",
    response_model=ImportacaoConfirmarResponse,
)
def confirmar_importacao(
    dados: ImportacaoConfirmarRequest,
    db_connection: Session = Depends(get_db),
    usuario=Depends(autorizar(PERFIS_GESTAO)),
):
    semestre = _buscar_semestre_valido(db_connection, dados.id_semestre)

    inseridos = 0
    ignorados = 0
    erros: List[ErroExecucaoImportacao] = []

    for item in dados.itens:
        # Revalida: alguém pode ter cadastrado a matrícula depois do preview
        if crud_estudante.buscar_estudante_por_matricula(db_connection, item.matricula):
            ignorados += 1
            continue

        try:
            novo = crud_estudante.criar_estudante_com_marcos(
                db_connection,
                matricula=item.matricula,
                nome_discente=item.nome,
                semestre=semestre,
                status_atual=item.status_atual,
                eh_bolsista=False,
                email=None,
                orientacoes=None,
            )
        except IntegrityError:
            # Cadastrada concorrentemente entre a checagem e o commit
            ignorados += 1
            continue
        except Exception as e:
            db_connection.rollback()
            erros.append(ErroExecucaoImportacao(
                matricula=item.matricula,
                motivo_erro=f"Falha ao cadastrar: {e}",
            ))
            continue

        # O estudante já está gravado; aplica suspensões/prorrogações nos prazos
        inseridos += 1
        try:
            recalcular_prazos_estudante(db_connection, novo.id_estudante)
        except Exception as e:
            db_connection.rollback()
            erros.append(ErroExecucaoImportacao(
                matricula=item.matricula,
                motivo_erro=f"Cadastrado, mas falhou ao recalcular prazos: {e}",
            ))

    return ImportacaoConfirmarResponse(
        inseridos=inseridos,
        ignorados_ja_existentes=ignorados,
        erros_execucao=erros,
    )