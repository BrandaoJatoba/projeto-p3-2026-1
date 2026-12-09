from enum import Enum

class StrEnum(str, Enum):
    """Classe base para Enums baseados em string."""

    def __str__(self) -> str:
        return str(self.value)


# ==========================================
# DISCIPLINAS
# ==========================================
class GrupoPesquisa(StrEnum):
    GRUPO_1 = "GRUPO 1" # Teoria da Computação, Análise de Algoritmos...
    GRUPO_2 = "GRUPO 2" # Metodologia e Técnicas de Computação
    GRUPO_3 = "GRUPO 3" # Sistemas de Computação
    GRUPO_4 = "GRUPO 4" # Outros
    GRUPO_5 = "GRUPO 5" # Disciplinas da gradução (não pertencentes ao Mestrado)

class NaturezaDisciplina(StrEnum):
    BASICAS = "BASICAS"
    ELETIVAS = "ELETIVAS"
    TOPICOS_ESPECIAIS = "TOPICOS_ESPECIAIS"
    ESTUDO_DIRIGIDO = "ESTUDO_DIRIGIDO"
    DOCENCIA = "DOCENCIA"