from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Boolean,
    ForeignKey,
)
from app.core.database import Base

# -- REQUISITO 1: Créditos Obtidos -- #

class HistoricoDisciplina(Base):
    
    """
    Registro de disciplinas cursadas pelo estudante em cada semestre,
    armazenando o conceito obtido, status. Créditos integralizados serão obtidos a partir da tabela disciplina e do conceito final (Aprovado, Reprovado, Trancado, etc.).
    1. A tabela historico_disciplinas é a entidade central para o requisito de acompanhamento de créditos obtidos, pois ela relaciona o estudante, a disciplina cursada e o semestre letivo correspondente.
    2. O conceito obtido em cada disciplina é armazenado nesta tabela, permitindo calcular os créditos integralizados com base nas disciplinas aprovadas.
    3. O status da disciplina (Aprovado, Reprovado, Trancado, etc.) também é registrado aqui, fornecendo informações sobre o desempenho acadêmico do estudante.
   """

    __tablename__ = "historico_disciplinas"

    id_historico = Column(Integer, primary_key=True, autoincrement=True)
    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), nullable=False)
    id_disciplina = Column(Integer, ForeignKey("disciplinas.id_disciplina"), nullable=False)
    id_semestre = Column(Integer, ForeignKey("semestres_letivos.id_semestre"), nullable=False)
    conceito = Column(String(5))
    status_disciplina = Column(String(20))

# --  Requisito 2: Estágio Docência -- #

class EstagioDocencia(Base):
    
    """
    Acompanhamento das atividades de estágio docência obrigatório, controlando o status da proposta inicial e a entrega do relatório final.
    """

    __tablename__ = "estagios_docencia"

    id_estagio = Column(Integer, primary_key=True, autoincrement=True)
    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), nullable=False)
    id_professor_supervisor = Column(Integer, ForeignKey("professores.id_professor"), nullable=False)
    id_disciplina = Column(Integer, ForeignKey("disciplinas.id_disciplina"), nullable=False)
    id_semestre = Column(Integer, ForeignKey("semestres_letivos.id_semestre"), nullable=False)
    status_proposta = Column(String(20))
    data_entrega_proposta = Column(Date)
    status_relatorio = Column(String(20))
    data_entrega_relatorio = Column(Date)

# -- Requisito 3: Proficiência Línguas -- #

class Proficiencia(Base):
    
    """
    Controle da comprovação de proficiência em língua estrangeira exigida
    pelo programa de pós-graduação.
    """

    __tablename__ = "proficiencias"

    id_proficiencia = Column(Integer, primary_key=True, autoincrement=True)
    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), nullable=False)
    status_certificado = Column(String(20))
    data_entrega_certificado = Column(Date)
    consolidada_sigaa = Column(Boolean, default=False)

class SubmissaoArtigo(Base):
    
    """
    Registro das submissões de artigos acadêmicos pelos alunos,
    armazenando Qualis, tipo de veículo e validação do colegiado.
    """

    __tablename__ = "submissoes_artigos"

    id_artigo = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String(270), nullable=False)
    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), nullable=False)
    status_comprovante = Column(String(20))
    data_entrega = Column(Date)
    qualis = Column(String(2))
    tipo = Column(String(20))
    status_validacao_colegiado = Column(String(20))

# -- Requisito 4: Dissertação -- #

class Dissertacao(Base):
    
    """
    Entidade central de acompanhamento da dissertação do mestrando,
    relacionando o estudante ao projeto e marcando o início da contagem dos prazos.
    """
    
    __tablename__ = "dissertacoes"

    id_dissertacao = Column(Integer, primary_key=True, autoincrement=True)
    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), unique=True, nullable=False)
    titulo = Column(String(255), nullable=True)
    data_inicio = Column(Date, nullable=False)

class Qualificacao(Base):
    
    """
    Acompanhamento do exame de qualificação da dissertação, registrando
    prazos limites, número de tentativas e resultado final da banca.
    """

    __tablename__ = "qualificacoes"

    id_qualificacao = Column(Integer, primary_key=True, autoincrement=True)
    id_dissertacao = Column(Integer, ForeignKey("dissertacoes.id_dissertacao"), nullable=False)
    prazo_maximo_qualificacao = Column(Date, nullable=False)
    status_qualificacao = Column(String(20))
    tentativa = Column(Integer, default=1)
    data_realizacao = Column(Date, nullable=True)

class Defesa(Base):
    __tablename__ = "defesas"

    # PK e FK
    id_defesa = Column(Integer, primary_key=True, autoincrement=True)
    id_dissertacao = Column(Integer, ForeignKey("dissertacoes.id_dissertacao"), nullable=False)

    # --- FASE 1: HOMOLOGAÇÃO DA BANCA ---
    data_solicitacao_banca = Column(Date, nullable=True)
    status_homologacao_banca = Column(String(20), default="PENDENTE")

    # --- FASE 2: REALIZAÇÃO E CONCEITO DA DEFESA ---
    prazo_maximo_defesa = Column(Date, nullable=False)
    data_realizacao = Column(Date, nullable=True)
    status_defesa = Column(String(20), default="PENDENTE")
    conceito_defesa = Column(String(30), nullable=True)
    prazo_versao_final = Column(Date, nullable=True)

    # --- FASE 3: EXPEDIÇÃO DE DIPLOMA (PÓS-DEFESA) ---
    prazo_limite_processo_diploma = Column(Date, nullable=True)
    status_processo_diploma = Column(String(30), default="PENDENTE")
    
class ProrrogacaoHistorico(Base):
    
    """
    Histórico de solicitações de extensão de prazos de qualificação ou defesa aprovadas ou indeferidas pelo colegiado.
    """

    __tablename__ = "prorrogacoes_historico"

    id_prorrogacao = Column(Integer, primary_key=True, autoincrement=True)
    id_estudante = Column(Integer, ForeignKey("estudantes.id_estudante"), nullable=False)
    tipo_prazo = Column(String(15))
    quantidade_meses = Column(Integer, nullable=False)
    data_pedido = Column(Date)
    resultado_pedido = Column(String(15))