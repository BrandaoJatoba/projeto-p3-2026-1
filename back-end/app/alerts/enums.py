from enum import Enum


class StrEnum(str, Enum):
    """Classe base para Enums baseados em string."""

    def __str__(self) -> str:
        return str(self.value)


# ==========================================
# HISTORICO_ALERTAS_ENVIADOS
# ==========================================
class CanalAlerta(StrEnum):
    EMAIL = "EMAIL"
    SISTEMA = "SISTEMA"


class StatusEnvioAlerta(StrEnum):
    ENVIADO = "ENVIADO"
    FALHA = "FALHA"
