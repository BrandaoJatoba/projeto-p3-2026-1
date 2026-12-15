from enum import Enum


class StrEnum(str, Enum):
    """Classe base para Enums baseados em string."""

    def __str__(self) -> str:
        return str(self.value)


# ==========================================
# USUARIOS E PERFIS
# ==========================================
class StatusContaUsuario(StrEnum):
    ATIVO = "ATIVO"
    INATIVO = "INATIVO"
    BLOQUEADO = "BLOQUEADO"


class NomePerfil(StrEnum):
    ADMIN = "ADMIN"
    SECRETARIA = "SECRETARIA"
    COORDENACAO = "COORDENACAO"
    DISCENTE = "DISCENTE"
