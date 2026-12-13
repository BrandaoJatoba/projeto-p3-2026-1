from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
)
from app.core.database import Base


class Disciplina(Base):
    __tablename__ = "disciplinas"
    
    id_disciplina = Column(Integer, primary_key=True, autoincrement=True)
    codigo_disciplina = Column(String(20), nullable=False)
    nome_disciplina = Column(String(150), nullable=False) # Aumentado para nomes longos
    grupo_disciplina = Column(String(30), nullable=False)   # GRUPO 1, GRUPO 2...
    natureza_disciplina = Column(String(30), nullable=False) # BASICAS, ELETIVAS...
    creditos = Column(Integer, nullable=False, default=4)
    eh_obrigatoria = Column(Boolean, nullable=False, default=False)
