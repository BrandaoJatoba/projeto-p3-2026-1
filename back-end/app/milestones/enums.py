from enum import Enum

class StrEnum(str, Enum):
    """Classe base para Enums baseados em string."""

    def __str__(self) -> str:
        return str(self.value)

# ==========================================
# HISTORICO_DISCIPLINAS
# ==========================================
class ConceitoHistorico(StrEnum):
    A = "A"
    B = "B"
    C = "C"
    D = "D"


class StatusDisciplina(StrEnum):
    APROVADO = "APROVADO"
    REPROVADO = "REPROVADO"
    PENDENTE = "PENDENTE"
    CANCELADO = "CANCELADO"

# ==========================================
# ESTAGIOS_DOCENCIA
# ==========================================
class StatusPropostaEstagio(StrEnum):
    SUBMETIDA = "SUBMETIDA"
    APROVADA = "APROVADA"
    PENDENTE = "PENDENTE"
    DISPENSA = "DISPENSA"
    CANCELADO = "CANCELADO"


class StatusRelatorioEstagio(StrEnum):
    SUBMETIDO = "SUBMETIDO"
    APROVADO = "APROVADO"
    PENDENTE = "PENDENTE"


# ==========================================
# PROFICIENCIAS
# ==========================================
class StatusCertificadoProficiencia(StrEnum):
    ENTREGUE = "ENTREGUE"
    PENDENTE = "PENDENTE"
    DISPENSA = "DISPENSA"
    APROVADA = "APROVADA"
    REPROVADA = "REPROVADA"


# ==========================================
# SUBMISSOES_ARTIGOS
# ==========================================
class StatusComprovanteArtigo(StrEnum):
    PUBLICADO = "PUBLICADO"
    SUBMETIDA = "SUBMETIDA"
    DISPENSA = "DISPENSA"
    NEGADO = "NEGADO"


class QualisArtigo(StrEnum):
    A1 = "A1"
    A2 = "A2"
    A3 = "A3"
    A4 = "A4"
    B1 = "B1"
    B2 = "B2"
    B3 = "B3"
    B4 = "B4"
    B5 = "B5"
    C = "C"


class TipoArtigo(StrEnum):
    PERIODICO = "PERIÓDICO"
    EVENTO = "EVENTO"
    CONFERENCIA = "CONFERÊNCIA"
    CAPITULO_LIVRO = "CAPÍTULO DE LIVRO"


class StatusValidacaoColegiadoArtigo(StrEnum):
    SUBMETIDA = "SUBMETIDA"
    APROVADA = "APROVADA"
    PENDENTE = "PENDENTE"
    REPROVADA = "REPROVADA"


# ==========================================
# QUALIFICACOES
# ==========================================
class StatusQualificacao(StrEnum):
    APROVADO = "APROVADO"
    PENDENTE = "PENDENTE"
    DISPENSA = "DISPENSA"
    REPROVADO = "REPROVADO"
    AGUARDANDO_NOVA_BANCA = "AGUARDANDO_NOVA_BANCA"
    REPROVADO_DEFINITIVO = "REPROVADO_DEFINITIVO"

# ==========================================
# DEFESAS
# ==========================================
class StatusDefesa(StrEnum):
    PENDENTE = "PENDENTE"
    DEFENDIDA = "DEFENDIDA"
    CONCLUIDO = "CONCLUIDO"
    EM_HOMOLOGACAO = "EM_HOMOLOGACAO"
    AGUARDANDO_VERSAO_FINAL = "AGUARDANDO_VERSAO_FINAL"
    CANCELADO = "CANCELADO"
    REPROVADO_DEFINITIVO = "REPROVADO_DEFINITIVO"
    REPROVADO_POR_PRAZO = "REPROVADO_POR_PRAZO"


class ConceitoDefesa(StrEnum):
    APROVADO = "APROVADO"
    APROVADO_CONDICIONALMENTE = "APROVADO_CONDICIONALMENTE"
    REPROVADO = "REPROVADO"


class StatusHomologacaoBanca(StrEnum):
    PENDENTE = "PENDENTE"
    SOLICITADA = "SOLICITADA"
    APROVADA_COLEGIADO = "APROVADA_COLEGIADO"


class StatusProcessoDiploma(StrEnum):
    PENDENTE = "PENDENTE"
    DOCUMENTACAO_ENVIADA = "DOCUMENTACAO_ENVIADA"
    PROCESSO_ABERTO = "PROCESSO_ABERTO"


# ==========================================
# PRORROGACOES_HISTORICO
# ==========================================
class TipoPrazoProrrogacao(StrEnum):
    QUALIFICACAO = "QUALIFICACAO"
    DEFESA = "DEFESA"


class ResultadoPedidoProrrogacao(StrEnum):
    DEFERIDO = "DEFERIDO"
    INDEFERIDO = "INDEFERIDO"
    EM_ANALISE = "EM ANÁLISE"
    