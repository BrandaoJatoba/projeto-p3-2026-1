# ⚙️ Back-end — Plataforma de Acompanhamento PPGI

API REST em **FastAPI** + **SQLAlchemy** + **SQLite**. A visão geral do projeto, as regras de negócio, o fluxo de alertas e o modelo de dados estão no [README principal](../README.md); este arquivo cobre só o que é específico do back-end.

## Requisitos

- Python 3.10+

## Primeira execução

Sempre a partir **desta pasta** (`back-end/`), porque o caminho do banco (`data/database_ppgi.db`) é relativo:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m scripts.init_database    # Windows: py -m scripts.init_database
python -m scripts.populate_mock    # opcional: 9 discentes de demonstração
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
| `python -m scripts.init_database` | Cria tabelas, perfis, usuários, disciplinas, tipos de prazo e gatilhos. É idempotente |
| `python -m scripts.init_database --forcar-templates` | Restaura o texto padrão de **todos** os gatilhos de alerta |
| `python -m scripts.populate_mock` | Insere discentes de demonstração (ignora os que já existem) |
| `python -m scripts.migrar_historico_alertas` | Migração pontual: adiciona `assunto` e `corpo_mensagem` em bancos antigos |
| `uvicorn main:app --reload` | Sobe a API em modo desenvolvimento |

Para **recriar o banco do zero**: apague `data/database_ppgi.db` e rode `init_database` e `populate_mock` de novo.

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
FRONTEND_URL=                      # origem de produção liberada no CORS
FRONTEND_URL_LOCAL=http://localhost:5173
FRONTEND_URL_LOCAL_2=http://127.0.0.1:5173
```

Em desenvolvimento, mantenha `EMAIL_MODO=console` para nunca enviar e-mail a discentes reais.

## Organização

```text
main.py                  # app, CORS e registro dos routers
app/
  core/                  # database, security (JWT/RBAC), config
  auth/                  # usuários, perfis, tokens
  people/                # estudantes, professores, orientações
  calendar/              # semestres letivos e suspensões
  curriculum/            # disciplinas
  milestones/            # histórico, estágio, proficiência, artigos,
                         # dissertação, qualificação, defesa, prorrogações
  eligibility/           # aptidão para defesa
  alerts/                # tipos de prazo, gatilhos, motor, minutas, disparo, histórico
  automation/            # importação de discentes (CSV do SIGAA)
scripts/                 # init_database, populate_mock, migrações pontuais
```

Cada módulo segue o padrão `models.py`, `enums.py`, `schemas.py`, `repositories/`, `services/`, `routers/`.

Regras de organização:

- **Cada enum, model e schema mora só no módulo dono.** Outros módulos importam dele (ex.: `alerts` usa `app.people.models.Estudante`); nada de cópias.
- **Rota** fala HTTP, **service** conhece a regra, **repository** conversa com o banco. Services não levantam `HTTPException`: levantam exceções de domínio (ou `ValueError`) e a rota traduz.
- `PERFIS_GESTAO` vem de `app.core.config`; não redefina nos routers.

## Adicionando um recurso

1. Modelo em `app/<modulo>/models.py` (e enum em `enums.py`, se houver).
2. Schemas em `app/<modulo>/schemas.py`.
3. Repository em `app/<modulo>/repositories/<recurso>.py`.
4. Router em `app/<modulo>/routers/<recurso>.py`, protegido com `Depends(autorizar(PERFIS_GESTAO))`.
5. Registro em `main.py` (`app.include_router(...)`).
6. Se o modelo mudou e já existem bancos em uso, escreva um script de migração idempotente em `scripts/` (o projeto não usa Alembic).
7. Se criou um módulo de models novo, importe-o em `scripts/init_database.py` para as tabelas serem criadas.

## Verificação rápida

Sem testes automatizados por enquanto: suba a API, abra `/docs`, clique em **Authorize** e exercite as rotas alteradas. Para ver o motor de alertas com a data dos dados de demonstração: `GET /alertas/pendentes?data_referencia=2026-11-30`.
