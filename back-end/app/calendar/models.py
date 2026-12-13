from sqlalchemy import (
                        Column,
                        Integer,
                        String,
                        Date,
                        ForeignKey,
                        )
from app.core.database import Base

class SemestreLetivo(Base):
    
    """
    Mapeamento dos períodos acadêmicos (ex: 2026.1), registrando datas
    efetivas de início, término e contagem de dias letivos.
    """

    __tablename__ = "semestres_letivos"

    id_semestre = Column(Integer, primary_key=True, autoincrement=True)
    codigo_semestre = Column(String(6), unique=True, nullable=False)
    data_inicio_real = Column(Date)
    data_fim_real = Column(Date)
    dias_letivos = Column(Integer)
    data_quinzena_override = Column(Date, nullable=True) # Campo opcional para caso a secretaria precise forçar uma data específica da quinzena (override da regra das 3 semanas)


class SuspensaoCalendario(Base):
    
    """
    Registro de paralisações ou suspensões de calendário (greves, prorrogativas)
    que impactam no cálculo de contagem de prazos acadêmicos.
    """

    __tablename__ = "suspensoes_calendario"

    id_suspensao = Column(Integer, primary_key=True, autoincrement=True)
    id_semestre = Column(Integer, ForeignKey("semestres_letivos.id_semestre"), nullable=False)
    motivo = Column(String(100))
    data_inicio_suspensao = Column(Date, nullable=False)
    data_fim_suspensao = Column(Date, nullable=True)
    dias_suspensos = Column(Integer, nullable=True)