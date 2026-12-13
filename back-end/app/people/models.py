from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Boolean,
    ForeignKey,
    Enum as SQLEnum,
    CheckConstraint,
    Index,
    text,
)
from sqlalchemy.orm import relationship
from app.core.database import Base
import app.people.enums

# -- Docentes -- #

class Professor(Base):
    
    """
    Registro dos professores do programa, atuando como orientadores/coorientadores de discentes ou supervisores em estágios de docência.
    """

    __tablename__ = "professores"

    id_professor = Column(Integer, primary_key=True, autoincrement=True)
    nome_professor = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=True)

    orientacoes = relationship("EstudanteOrientador", back_populates="professor")

# -- Discentes -- #

class Estudante(Base):
    
    """
    Cadastro central dos discentes do programa contendo informações acadêmicas,
    vínculos de orientação (N:N), status de bolsa e prazo limite do SIGAA.
    """

    __tablename__ = "estudantes"

    id_estudante = Column(Integer, primary_key=True, autoincrement=True)
    matricula = Column(String(20), unique=True, nullable=False)
    nome_discente = Column(String(100), nullable=False)
    status_atual = Column(
        SQLEnum(app.people.enums.StatusEstudanteEnum, name="status_estudante_enum"), 
        nullable = False, 
        default = app.people.enums.StatusEstudanteEnum.ATIVO
    )    
    id_semestre = Column(Integer, ForeignKey("semestres_letivos.id_semestre"), nullable=False)
    eh_bolsista = Column(Boolean, default=False)
    prazo_conclusao_sigaa = Column(Date, nullable=True)
    email = Column(String(100), unique=True, nullable=True)

    orientacoes = relationship(
        "EstudanteOrientador",
        back_populates="estudante",
        cascade="all, delete-orphan",
    )

# -- Orientação -- #


class EstudanteOrientador(Base):
    """
    Tabela associativa (N:N) que vincula discentes aos seus professores orientadores
    e coorientadores, garantindo no máximo um orientador principal por discente.
    """

    __tablename__ = "estudantes_orientadores"

    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), primary_key=True)
    id_professor = Column(Integer, ForeignKey("professores.id_professor"), primary_key=True)
    tipo_orientacao = Column(String(20), nullable=False, default="ORIENTADOR")

    __table_args__ = (
        CheckConstraint(
            "tipo_orientacao IN ('ORIENTADOR', 'COORIENTADOR')",
            name="ck_tipo_orientacao",
        ),
        Index(
            "uq_estudante_orientador_principal",
            "id_estudante",
            unique=True,
            sqlite_where=text("tipo_orientacao = 'ORIENTADOR'"),
            postgresql_where=text("tipo_orientacao = 'ORIENTADOR'"),
        ),
    )

    estudante = relationship("Estudante", back_populates="orientacoes")
    professor = relationship("Professor", back_populates="orientacoes")
