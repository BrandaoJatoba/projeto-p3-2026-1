from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from calendar.repositories import suspension as suspensao  # Módulo com as funções CRUD geradas anteriormente
from schemas import SuspensaoCalendarioCreate, SuspensaoCalendarioUpdate, SuspensaoCalendarioResponse
from core.security import autorizar
from milestones.services.prazos_service import aplicar_suspensao_global # Importação do serviço

router = APIRouter(prefix="/configuracoes/suspensoes", tags=["Suspensoes"])

PERFIS_GESTAO = ["SECRETARIA", "COORDENACAO", "ADMIN"]

@router.post("", response_model=SuspensaoCalendarioResponse, status_code=status.HTTP_201_CREATED)
def criar_suspensao(
    dados: SuspensaoCalendarioCreate,
    db: Session = Depends(get_db),
    usuario_atual = Depends(autorizar(PERFIS_GESTAO))
):
    nova_suspensao = suspensao.criar_suspensao_calendario(db=db, **dados.model_dump())
    
    # Caso 1: Cadastrada com dados completos (início e fim)
    if nova_suspensao.data_inicio_suspensao and nova_suspensao.data_fim_suspensao:
        aplicar_suspensao_global(db)
        
    return nova_suspensao

@router.get("", response_model=List[SuspensaoCalendarioResponse])
def listar_todas_suspensoes(
    db: Session = Depends(get_db),
    usuario_atual = Depends(autorizar(PERFIS_GESTAO))
):
    registros = suspensao.listar_todas_suspensoes(db=db)
    return registros

@router.get("/{id_suspensao}", response_model=SuspensaoCalendarioResponse)
def obter_suspensao_por_id(
    id_suspensao: int,
    db: Session = Depends(get_db),
    usuario_atual = Depends(autorizar(PERFIS_GESTAO))
):
    registro = suspensao.buscar_suspensao(db=db, id_suspensao=id_suspensao)
    if not registro:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suspensão não encontrada.")
    return registro

@router.put("/{id_suspensao}", response_model=SuspensaoCalendarioResponse)
def atualizar_suspensao(
    id_suspensao: int,
    dados: SuspensaoCalendarioUpdate,
    db: Session = Depends(get_db),
    usuario_atual = Depends(autorizar(PERFIS_GESTAO))
):
    dados_atualizacao = dados.model_dump(exclude_unset=True)

    existente = suspensao.buscar_suspensao(db=db, id_suspensao=id_suspensao)
    if not existente:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suspensão não encontrada para atualização.")

    # Valida e recalcula usando o que já está salvo + o que chegou na requisição
    inicio = dados_atualizacao.get("data_inicio_suspensao", existente.data_inicio_suspensao)
    fim = dados_atualizacao.get("data_fim_suspensao", existente.data_fim_suspensao)
    if inicio and fim:
        if fim < inicio:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A data de fim da suspensão não pode ser anterior à data de início.",
            )
        mudou_datas = "data_inicio_suspensao" in dados_atualizacao or "data_fim_suspensao" in dados_atualizacao
        if mudou_datas and dados_atualizacao.get("dias_suspensos") is None:
            dados_atualizacao["dias_suspensos"] = (fim - inicio).days + 1

    registro_atualizado = suspensao.atualizar_suspensao(
        db=db, 
        id_suspensao=id_suspensao, 
        dados_atualizacao=dados_atualizacao
    )
    
    if not registro_atualizado:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suspensão não encontrada para atualização.")
    
    # Caso 2: Atualização inserindo a data final ou modificando as datas
    if registro_atualizado.data_inicio_suspensao and registro_atualizado.data_fim_suspensao:
        aplicar_suspensao_global(db)
        
    return registro_atualizado

@router.delete("/{id_suspensao}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_suspensao_rota(
    id_suspensao: int,
    db: Session = Depends(get_db),
    usuario_atual = Depends(autorizar(PERFIS_GESTAO))
):
    sucesso = suspensao.deletar_suspensao(db=db, id_suspensao=id_suspensao)
    if not sucesso:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Suspensão não encontrada para exclusão.")
    
    # Caso 3: Remoção de uma suspensão (recalcula sem ela)
    aplicar_suspensao_global(db)
    
    return None