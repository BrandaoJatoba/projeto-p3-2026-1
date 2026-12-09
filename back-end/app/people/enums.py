from enum import Enum

class StrEnum(str, Enum):
    """Classe base para Enums baseados em string."""

    def __str__(self) -> str:
        return str(self.value)


# =========================================
# ESTUDANTES E ORIENTAÇÃO
# =========================================
class StatusEstudanteEnum(StrEnum):
    ATIVO = "ATIVO"
    TRANCADO = "TRANCADO"
    PROCESSO_DESLIGAMENTO = "PROCESSO DE DESLIGAMENTO"
    DESLIGADO = "DESLIGADO"
    POS_DEFESA = "PÓS DEFESA"
    TITULADO = "TITULADO"


class TipoOrientacao(StrEnum):
    ORIENTADOR = "ORIENTADOR"
    COORIENTADOR = "COORIENTADOR"
    