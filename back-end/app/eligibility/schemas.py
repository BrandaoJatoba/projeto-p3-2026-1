from pydantic import BaseModel
from typing import List

# ===================================================
# Endpoint Apto para defesa
# ==================================================

class DetalheCreditos(BaseModel):
    total_valido: int
    basicas: int
    eletivas: int
    topicos_especiais: int
    estudo_dirigido: int
    requisito_obrigatorias_cumprido: bool

class RequisitosDefesa(BaseModel):
    creditos: bool
    proficiencia: bool
    estagio_docencia: bool
    qualificacao: bool
    artigo: bool

class StatusDefesaResponse(BaseModel):
    id_estudante: int
    apto_para_defesa: bool
    detalhe_creditos: DetalheCreditos
    requisitos: RequisitosDefesa
    pendencias_detalhadas: List[str]
