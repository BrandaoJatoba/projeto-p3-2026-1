"""
RN04 — Desligamento por rendimento acadêmico.

O discente é desligado automaticamente se:
  (a) tirar conceito "D" duas vezes na MESMA disciplina;
  (b) obtiver dois conceitos "D" no MESMO período letivo; ou
  (c) reprovar em disciplinas que somem 30% dos créditos totais do curso (24).

Chame `aplicar_desligamento_por_rendimento` depois de criar/alterar um registro
do histórico de disciplinas. Só age sobre discentes ATIVOS.
"""

import logging
from collections import Counter
from typing import List

from sqlalchemy.orm import Session

from app.people.models import Estudante
from app.people.enums import StatusEstudanteEnum
from app.curriculum.models import Disciplina
from app.milestones.models import HistoricoDisciplina
from app.milestones.enums import ConceitoHistorico, StatusDisciplina

logger = logging.getLogger(__name__)

CREDITOS_TOTAIS_CURSO = 24
PERCENTUAL_REPROVACAO_LIMITE = 0.30

# Decisão a confirmar com a coordenação: DESLIGADO (literal da RN04) ou
# PROCESSO_DESLIGAMENTO (deixa a Secretaria confirmar antes). Troque aqui.
STATUS_APLICADO = StatusEstudanteEnum.DESLIGADO


def verificar_desligamento_por_rendimento(db: Session, id_estudante: int) -> List[str]:
    """Devolve os motivos da RN04 que se aplicam ao discente (lista vazia = nenhum)."""
    registros = (
        db.query(HistoricoDisciplina, Disciplina)
        .join(Disciplina, HistoricoDisciplina.id_disciplina == Disciplina.id_disciplina)
        .filter(HistoricoDisciplina.id_estudante == id_estudante)
        .all()
    )

    d_por_disciplina: Counter = Counter()
    d_por_semestre: Counter = Counter()
    creditos_reprovados = 0

    for hist, disc in registros:
        if hist.conceito == ConceitoHistorico.D.value:
            d_por_disciplina[hist.id_disciplina] += 1
            d_por_semestre[hist.id_semestre] += 1
        if hist.status_disciplina == StatusDisciplina.REPROVADO.value:
            creditos_reprovados += disc.creditos

    motivos: List[str] = []
    if any(qtd >= 2 for qtd in d_por_disciplina.values()):
        motivos.append("Conceito D duas vezes na mesma disciplina.")
    if any(qtd >= 2 for qtd in d_por_semestre.values()):
        motivos.append("Dois conceitos D no mesmo período letivo.")
    limite = CREDITOS_TOTAIS_CURSO * PERCENTUAL_REPROVACAO_LIMITE
    if creditos_reprovados >= limite:
        motivos.append(
            f"Reprovação em {creditos_reprovados} créditos (limite: 30% de {CREDITOS_TOTAIS_CURSO} = {limite:.1f})."
        )
    return motivos


def aplicar_desligamento_por_rendimento(db: Session, id_estudante: int) -> List[str]:
    """Aplica a RN04 se for o caso. Devolve os motivos (vazio se nada foi feito)."""
    estudante = db.query(Estudante).filter(Estudante.id_estudante == id_estudante).first()
    if estudante is None or estudante.status_atual != StatusEstudanteEnum.ATIVO:
        return []

    motivos = verificar_desligamento_por_rendimento(db, id_estudante)
    if motivos:
        estudante.status_atual = STATUS_APLICADO
        db.commit()
        logger.warning("RN04: estudante %s -> %s. Motivos: %s", id_estudante, STATUS_APLICADO.value, "; ".join(motivos))
    return motivos
