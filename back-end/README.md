# ⚙️ Back-end — Plataforma de Acompanhamento PPGI

API REST em **FastAPI** + **SQLAlchemy** + **SQLite**. A visão geral do projeto, as regras de negócio, o fluxo de alertas e o modelo de dados estão no [README principal](../README.md); este arquivo cobre só o que é específico do back-end.

## Requisitos

- Python 3.10+

## Primeira execução

Sempre a partir **desta pasta** (`back-end/`), porque o caminho do banco (`dados/database_ppgi.db`) é relativo:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m db.init_database         # Windows: py -m db.init_database
python -m db.populate_mock         # opcional: 9 discentes de demonstração
uvicorn main:app --reload
```

| Recurso | URL |
| :-- | :-- |
| API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |

Usuários de teste (um por perfil, senha `senha123`): `admin.ppgi@ic.ufal.br`, `secretaria.ppgi@ic.ufal.br`, `coordenacao.ppgi@ic.ufal.br`, `discente.ppgi@ic.ufal.br`. **Troque as senhas antes de qualquer deploy.**

## Comandos úteis

| Comando | O que faz |
| :-- | :-- |
| `python -m db.init_database` | Cria tabelas, perfis, usuários, disciplinas, tipos de prazo e gatilhos. É idempotente |
| `python -m db.init_database --forcar-templates` | Restaura o texto padrão de **todos** os gatilhos de alerta |
| `python -m db.populate_mock` | Insere discentes de demonstração (ignora os que já existem) |
| `python -m db.migrar_historico_alertas` | Migração pontual: adiciona `assunto` e `corpo_mensagem` em bancos antigos |
| `uvicorn main:app --reload` | Sobe a API em modo desenvolvimento |

Para **recriar o banco do zero**: apague `dados/database_ppgi.db` e rode `init_database` e `populate_mock` de novo.

## Variáveis de ambiente (`back-end/.env`)

```dotenv
EMAIL_MODO=console                 # console (não envia, só imprime) | smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORTA=587                     # 465 = SSL direto; demais = STARTTLS
SMTP_USUARIO=
SMTP_SENHA=
SMTP_REMETENTE=
SMTP_NOME_REMETENTE=Secretaria PPGI/UFAL
EMAIL_REDIRECIONAR_PARA=           # em testes, desvia todo e-mail para este endereço
```

Em desenvolvimento, mantenha `EMAIL_MODO=console` para nunca enviar e-mail a discentes reais.

## Organização

```text
main.py            # app, CORS e registro dos routers
security.py        # JWT e controle de acesso por perfil (RBAC)
schemas.py         # contratos Pydantic de entrada/saída
rotas/             # HTTP: valida, decide status codes
services/          # regras de negócio (prazos, alertas, bancas, aptidão, RN04...)
db/                # modelos, enums, CRUDs, init e mock
```

Regra de ouro: **rota** fala HTTP, **service** conhece a regra, **db** conversa com o banco. Services não levantam `HTTPException`: levantam exceções de domínio (ou `ValueError`) e a rota traduz.

## Adicionando um recurso

1. Modelo em `db/models.py` (e enum em `db/enumStatus.py`, se houver).
2. Schemas em `schemas.py`.
3. CRUD em `db/<recurso>.py`.
4. Router em `rotas/<recurso>.py`, protegido com `Depends(autorizar(PERFIS_GESTAO))`.
5. Registro em `main.py` (`app.include_router(...)`).
6. Se o modelo mudou e já existem bancos em uso, escreva um script de migração idempotente (o projeto não usa Alembic).

## Verificação rápida

Sem testes automatizados por enquanto: suba a API, abra `/docs`, clique em **Authorize** e exercite as rotas alteradas. Para ver o motor de alertas com a data dos dados de demonstração: `GET /alertas/pendentes?data_referencia=2026-11-30`.
