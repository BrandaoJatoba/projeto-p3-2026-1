from app.auth.enums import NomePerfil

SECRET_KEY = "chave_secreta_provisoria_com_tamanho_grande"  # substituir por uma chave secreta segura em produção
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_DAYS = 7

# Perfis que gerenciam discentes, prazos e alertas. Importe daqui; não redefina nos routers.
PERFIS_GESTAO = [
    NomePerfil.SECRETARIA.value,
    NomePerfil.COORDENACAO.value,
    NomePerfil.ADMIN.value,
]
