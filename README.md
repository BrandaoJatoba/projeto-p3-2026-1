<div align="center">

# 🎓 Plataforma de Acompanhamento Acadêmico — PPGI/UFAL

**Chega de planilhas: prazos, requisitos e alertas dos discentes de pós-graduação em um só lugar.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API%20REST-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-D71F00)
![SQLite](https://img.shields.io/badge/SQLite-Banco%20de%20Dados-003B57?logo=sqlite&logoColor=white)
![Vue](https://img.shields.io/badge/Vue.js-Front--end-4FC08D?logo=vuedotjs&logoColor=white)
![Auth](https://img.shields.io/badge/Auth-JWT%20%2B%20RBAC-blueviolet)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-yellow)

*Projeto da disciplina de **Programação Web (P3)** — Instituto de Computação, Universidade Federal de Alagoas (IC/UFAL).*

</div>

---

## 📑 Sumário

1. [Sobre o projeto](#-sobre-o-projeto)
2. [Funcionalidades](#-funcionalidades)
3. [Arquitetura e stack](#-arquitetura-e-stack)
4. [Estrutura do repositório](#-estrutura-do-repositório)
5. [Como executar](#-como-executar)
6. [Configuração (.env)](#-configuração-env)
7. [Autenticação e perfis de acesso](#-autenticação-e-perfis-de-acesso)
8. [Referência da API](#-referência-da-api)
9. [Regras de negócio implementadas](#-regras-de-negócio-implementadas)
10. [Motor de alertas](#-motor-de-alertas)
11. [Modelo de dados](#-modelo-de-dados)
12. [Dados de demonstração (mock)](#-dados-de-demonstração-mock)
13. [Estado atual e roadmap](#-estado-atual-e-roadmap)
14. [Pontos de atenção conhecidos](#-pontos-de-atenção-conhecidos)
15. [Como contribuir](#-como-contribuir)
16. [Equipe](#-equipe)

---

## 📖 Sobre o projeto

A Secretaria do **Programa de Pós-Graduação em Informática (PPGI)** da UFAL acompanhava cerca de **200 discentes** por meio de planilhas: estágio docência, proficiência, artigos, qualificação, defesa, prorrogações… Tudo manual, sujeito a esquecimentos e sem alertas automáticos.

Esta plataforma **substitui as planilhas** por um sistema web que:

- centraliza o cadastro de discentes, orientadores e marcos acadêmicos;
- **calcula automaticamente os prazos** regimentais (qualificação e defesa), descontando greves/suspensões de calendário e somando prorrogações deferidas;
- **gera alertas e minutas de e-mail** para discentes (com cópia aos orientadores), com revisão da Secretaria antes do envio;
- verifica se o discente está **apto para a defesa** conforme o checklist do Regimento;
- mantém um **histórico auditável** de todos os alertas enviados.

> 💡 **Quem usa?** Secretaria, Coordenação/Colegiado e Administradores (hoje). Discentes terão um portal próprio numa fase futura.

---

## ✨ Funcionalidades

| Módulo | O que faz | Status |
| :-- | :-- | :-: |
| 🔐 **Autenticação** | Login com JWT (access + refresh token), renovação automática de sessão no front-end, logout com revogação, RBAC por perfil | ✅ |
| 👩‍🎓 **Estudantes** | Cadastro com criação atômica de dissertação, qualificação e defesa; N:N de orientadores/coorientadores; filtros e paginação | ✅ |
| 📚 **Disciplinas e histórico** | Catálogo (grupos 1–4, naturezas), histórico de conceitos e **desligamento automático por rendimento** (RN04) | ✅ |
| 📝 **Requisitos obrigatórios** | Proficiência, estágio docência, artigos (Qualis), qualificação, defesa, dissertação | ✅ |
| ⏳ **Prorrogações** | Pedidos de até 6 meses (RN07) com recálculo automático dos prazos | ✅ |
| 🗓️ **Calendário** | Semestres letivos e suspensões (greves) que estendem prazos; os dias suspensos são calculados automaticamente | ✅ |
| ✅ **Aptidão para defesa** | Checklist automático de créditos, proficiência, estágio, qualificação e artigo | ✅ |
| 🔔 **Alertas** | Varredura de prazos, minutas com variáveis (o texto sempre mostra a situação real do prazo), disparo individual/lote, reenvio, histórico | ✅ |
| ⚙️ **Configuração de alertas** | Tipos de prazo e gatilhos (dias de antecedência + template) editáveis | ✅ |
| 🧮 **Resultado de bancas** | Aplica regras do Regimento: 12 créditos antes da qualificação (RN06), reprovação, 2ª tentativa e prazos de versão final | ✅ |
| 📥 **Importação SIGAA (CSV)** | Pré-visualização classificada (novos / já cadastrados / com erro) e confirmação em lote; detecta codificação e delimitador | ✅ |
| 📄 **Importação SIGAA (PDF)** | Leitura de relatórios em PDF | 🚧 planejado |
| 📊 **Dashboards e relatórios (CAPES, docentes)** | Painéis consolidados | 🚧 planejado |
| 🎓 **Egressos / Portal do aluno / Recredenciamento** | Funcionalidades futuras | 🗺️ roadmap |

---

## 🏗️ Arquitetura e stack

O sistema usa **front-end e back-end desacoplados**, comunicando-se por uma **API REST/JSON**. O back-end é organizado em camadas, cada uma com uma responsabilidade clara.

```mermaid
flowchart LR
    U([👤 Secretaria / Coordenação]) --> F["Front-end<br/>Vue.js + Vite + Tailwind"]
    F -- "HTTP / JSON + JWT" --> R

    subgraph B["Back-end (FastAPI)"]
        direction TB
        R["rotas/<br/>HTTP, validação, status codes"] --> S["services/<br/>regras de negócio"]
        R --> C["db/<br/>CRUD (SQLAlchemy)"]
        S --> C
        R -. "Pydantic" .- SC["schemas.py"]
    end

    C --> DB[("SQLite<br/>dados/database_ppgi.db")]
    S -- "SMTP" --> M[["📧 Servidor de e-mail<br/>(Gmail / UFAL)"]]
```

| Camada | Tecnologia | Por quê |
| :-- | :-- | :-- |
| API | **FastAPI** + Uvicorn | Rápido, tipado, documentação Swagger automática |
| Validação | **Pydantic v2** | Contratos de entrada/saída claros |
| ORM | **SQLAlchemy 2** | Modelos declarativos; SQLite com `PRAGMA foreign_keys=ON` |
| Banco | **SQLite** | Poucos acessos simultâneos, zero configuração |
| Segurança | **PyJWT**, **Argon2** | Tokens assinados e hash de senha moderno |
| Datas | **python-dateutil** | Aritmética de meses (`relativedelta`) |
| E-mail | **smtplib** (stdlib) + `email-validator` | Envio SMTP com *retry* e modo console para testes |
| Front-end | **Vue 3 + Vite + Tailwind CSS 4 + Pinia + Vue Router** | Curva de aprendizado menor; rotas protegidas por perfil (CORS liberado para `localhost:5173`) |
| Arquivos | `csv` (stdlib), `python-multipart`; `pandas`/`pdfplumber` previstos | Importação de CSV do SIGAA (PDF planejado) |

### Princípios de organização do back-end

- **`rotas/`** fala HTTP: recebe schemas, decide `400/404/409/422` e devolve a resposta.
- **`db/`** fala com o banco: funções CRUD simples, sem regras de negócio.
- **`services/`** conhece as regras: prazos, alertas, minutas, aptidão, resultados de banca. *Não conhece HTTP* — sinaliza erros com exceções próprias que a rota traduz em status codes.

---

## 🗂️ Estrutura do repositório

```text
.
├── back-end/
│   ├── main.py                     # App FastAPI, CORS e registro das rotas
│   ├── security.py                 # JWT, dependências de autenticação/autorização (RBAC)
│   ├── schemas.py                  # Schemas Pydantic (entrada/saída)
│   ├── requirements.txt
│   │
│   ├── rotas/                      # Camada HTTP (routers)
│   │   ├── auth.py  logout.py  importacao.py
│   │   ├── estudante.py  professor.py  disciplina.py  historicodisciplina.py
│   │   ├── proficiencia.py  estagio.py  artigo.py
│   │   ├── dissertacao.py  qualificacao.py  defesa.py  prorrogacoes.py
│   │   ├── semestre.py  suspensao.py  prazo.py  gatilho.py
│   │   ├── aptidao.py
│   │   └── alerta.py  historico_alerta.py
│   │
│   ├── services/                   # Regras de negócio
│   │   ├── academic_tracking_service.py   # Prazos regimentais iniciais
│   │   ├── prazos_service.py              # Recálculo (prorrogações + suspensões)
│   │   ├── resultado_bancas_service.py    # Atas de qualificação e defesa
│   │   ├── aptidao_service.py             # Checklist de aptidão para defesa
│   │   ├── rendimento_service.py          # RN04: desligamento por rendimento
│   │   ├── alerta_scanner_service.py      # Motor de varredura de alertas
│   │   ├── importacao_discentes_service.py # Parsing/classificação do CSV do SIGAA
│   │   ├── minuta_service.py              # Geração de minutas de e-mail
│   │   ├── alerta_disparo_service.py      # Disparo individual / lote / reenvio
│   │   └── email_service.py               # SMTP (modos console e smtp)
│   │
│   └── db/                         # Persistência
│       ├── database.py             # Engine, SessionLocal, get_db
│       ├── models.py               # Modelos SQLAlchemy
│       ├── enumStatus.py           # Enums de domínio
│       ├── init_database.py        # Cria tabelas + dados padrão
│       ├── populate_mock.py        # Dados sintéticos para desenvolvimento
│       ├── migrar_historico_alertas.py  # Migração pontual (sem Alembic)
│       └── *.py                    # CRUDs (estudante, defesa, alerta, ...)
│
├── front-end/                      # Aplicação Vue 3 (Vite + Tailwind + Pinia)
│   ├── .env.example                # VITE_API_URL
│   └── src/
│       ├── services/api.js         # API_URL + apiFetch (token e renovação automática)
│       └── {views,components,stores,router,layouts}
└── docs/                           # Requisitos, Design (SDD) e Modelagem (adicionar — ver pontos de atenção)
```

---

## 🚀 Como executar

### Pré-requisitos

- **Python 3.10+**
- **Node.js 22.18+ ou 24.12+** (exigido pelo `package.json` do front-end)
- Git

### 1. Clonar o repositório

```bash
git clone https://github.com/BrandaoJatoba/projeto-p3-2026-1.git
cd projeto-p3-2026-1
git checkout dev                 # branch de desenvolvimento
```

### 2. Back-end

```bash
cd back-end

# (recomendado) ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows

pip install -r requirements.txt
```

**Crie o banco, os perfis, os prazos/gatilhos padrão, o catálogo de disciplinas e os usuários iniciais** (execute *dentro* de `back-end/`):

```bash
py -m db.init_database           # Windows
python -m db.init_database       # Linux/macOS
```

Rodar o `init_database` de novo é seguro (é idempotente): ele só completa o que falta e atualiza os textos de alerta que ainda estão no padrão antigo, **sem apagar** o que a Secretaria personalizou. Para restaurar o texto padrão de todos os gatilhos: `python -m db.init_database --forcar-templates`.

**(Opcional) Carregue dados de demonstração** — 9 cenários de discentes, professores, semestres, suspensões e alertas:

```bash
python -m db.populate_mock
```

> 🔄 O mock ignora discentes que já existem. Para recarregar do zero, **apague `dados/database_ppgi.db`** e rode de novo os dois comandos acima.

**Suba a API:**

```bash
uvicorn main:app --reload
```

| Recurso | URL |
| :-- | :-- |
| API | http://localhost:8000 |
| Swagger (docs interativa) | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

> ⚠️ O caminho do banco (`dados/database_ppgi.db`) é **relativo**: sempre execute os comandos a partir de `back-end/`.

### 3. Front-end

```bash
cd front-end
cp .env.example .env             # Windows: copy .env.example .env
npm install
npm run dev                      # http://localhost:5173
```

O endereço da API vem de `VITE_API_URL` (em `front-end/.env`; padrão `http://localhost:8000`). O CORS do back-end libera `http://localhost:5173` e `http://127.0.0.1:5173`.

#### Telas do front-end

| Rota | Tela | Perfis |
| :-- | :-- | :-- |
| `/login` · `/home` | Autenticação e redirecionamento | todos |
| `/dashboard` | Painel da Secretaria | SECRETARIA, COORDENACAO, ADMIN |
| `/estudantes` · `/estudantes/:id` | Listagem e detalhe do discente (disciplinas, estágios, artigos, proficiência, qualificação, defesa) | gestão |
| `/importacao` | Upload do CSV do SIGAA com prévia e confirmação | gestão |
| `/central-alertas` · `/alertas` | Fila de pendências, minutas e histórico de alertas | gestão (`/alertas`: SECRETARIA, ADMIN) |
| `/semestres` · `/suspensoes` · `/configuracoes` | Calendário, greves e réguas de alerta | gestão |
| `/professores` · `/disciplinas` | Cadastros base | gestão |

### 4. Credenciais de teste

Criadas pelo `init_database` (uma conta por perfil):

| Perfil | E-mail | Senha |
| :-- | :-- | :-- |
| ADMIN | `admin.ppgi@ic.ufal.br` | `senha123` |
| SECRETARIA | `secretaria.ppgi@ic.ufal.br` | `senha123` |
| COORDENACAO | `coordenacao.ppgi@ic.ufal.br` | `senha123` |
| DISCENTE | `discente.ppgi@ic.ufal.br` | `senha123` |

> 🔒 **Troque estas senhas e a `SECRET_KEY` antes de qualquer deploy.**

### 5. Testando rapidamente (cURL)

```bash
# 1) Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"secretaria.ppgi@ic.ufal.br","senha":"senha123"}'

# 2) Use o access_token retornado
curl http://localhost:8000/alertas/pendentes \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

No Swagger (`/docs`), clique em **Authorize** e informe e-mail/senha para testar as rotas protegidas.

---

## ⚙️ Configuração (.env)

Crie `back-end/.env` (o arquivo é carregado automaticamente no `main.py`):

```dotenv
# --- Envio de e-mail ---------------------------------------------------------
# "console" (padrão): NÃO envia; imprime o e-mail no terminal do uvicorn.
# "smtp": envia de verdade.
EMAIL_MODO=console

# Necessárias apenas em EMAIL_MODO=smtp
SMTP_HOST=smtp.gmail.com
SMTP_PORTA=587                       # 465 = SSL direto; demais = STARTTLS
SMTP_USUARIO=secretaria@exemplo.com
SMTP_SENHA=senha-de-app
SMTP_REMETENTE=secretaria@exemplo.com
SMTP_NOME_REMETENTE=Secretaria PPGI/UFAL

# Ambiente de teste: desvia TODO e-mail (e remove o CC) para um único endereço,
# com aviso dos destinatários originais no topo da mensagem.
EMAIL_REDIRECIONAR_PARA=
```

> 🛡️ **Dica de segurança:** em desenvolvimento, mantenha `EMAIL_MODO=console` para nunca enviar e-mail a alunos reais por engano. Para testar o SMTP de verdade, use `EMAIL_REDIRECIONAR_PARA` com o seu próprio e-mail.

O envio tenta até **3 vezes** com espera exponencial (1 s, 2 s) antes de registrar `FALHA`.

### Front-end (`front-end/.env`)

```dotenv
VITE_API_URL=http://localhost:8000
```

- Só variáveis iniciadas por `VITE_` ficam visíveis ao código do navegador.
- O valor é **gravado no build**: em produção, defina `VITE_API_URL` **antes** de `npm run build`.
- Reinicie o `npm run dev` depois de alterar o `.env`.
- O `.env` não é versionado; o `.env.example` é.

---

## 🔐 Autenticação e perfis de acesso

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as API
    participant D as Banco
    C->>A: POST /auth/login (email, senha)
    A->>D: valida usuário ATIVO + hash Argon2
    A->>D: salva refresh token (dispositivo, expiração)
    A-->>C: access_token (60 min) + refresh_token (7 dias) + perfis
    C->>A: GET /estudantes  (Authorization: Bearer ...)
    A->>A: decodifica JWT → carrega usuário → confere perfil
    A-->>C: 200 OK  (ou 401 / 403)
    C->>A: POST /auth/refresh (refresh_token)
    A->>D: confere assinatura, tipo, expiração e revogação
    A-->>C: novo access_token
    C->>A: POST /logout (refresh_token)
    A->>D: marca refresh token como revogado
```

| Perfil | Descrição | Acesso atual |
| :-- | :-- | :-- |
| `ADMIN` | Administrador | Total (inclui `DELETE` de prazos e gatilhos) |
| `SECRETARIA` | Operação diária | Rotas de gestão |
| `COORDENACAO` | Coordenação/Colegiado | Rotas de gestão |
| `DISCENTE` | Estudante | Reservado ao futuro portal do aluno |

As rotas de gestão usam `Depends(autorizar(["SECRETARIA", "COORDENACAO", "ADMIN"]))`.

**No front-end**, toda chamada autenticada passa por `apiFetch` (`src/services/api.js`): ele envia o `Authorization`, e, se a API responder `401`, chama `POST /auth/refresh` **uma única vez** (mesmo com várias requisições simultâneas), repete a chamada original e, se a renovação falhar, limpa a sessão e leva o usuário ao `/login`. As chamadas de login e logout usam `fetch` direto.

> O refresh token **não** é aceito como access token: a API devolve `401` se ele for usado em uma rota comum.

---

## 📡 Referência da API

Todas as rotas (exceto login) exigem `Authorization: Bearer <token>`. A documentação interativa completa está em **`/docs`**.

<details>
<summary><b>🔑 Autenticação</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| POST | `/auth/login` | Retorna access/refresh token e perfis |
| POST | `/auth/refresh` | Troca um refresh token válido por um novo access token |
| POST | `/logout` | Revoga o refresh token (exige access token) |

</details>

<details>
<summary><b>👩‍🎓 Estudantes e orientação</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| POST | `/estudantes` | Cadastra e **inicializa dissertação, qualificação e defesa** numa só transação |
| GET | `/estudantes` | Lista paginada. Filtros: `status_atual`, `id_semestre`, `id_orientador`, `tipo_orientacao`, `eh_bolsista`, `busca`, `ordenar_por`, `ordem_desc` |
| GET | `/estudantes/{id}` | Perfil detalhado (dissertação, qualificação, defesa) |
| PUT | `/estudantes/{id}` | Atualiza dados, status e orientações |
| POST | `/estudantes/{id}/orientadores` | Vincula/atualiza orientador ou coorientador |
| DELETE | `/estudantes/{id}/orientadores/{id_professor}` | Desvincula docente |

> Não há `DELETE /estudantes`: a saída do programa (desligamento, titulação) é feita alterando `status_atual`, **preservando o histórico acadêmico**.

</details>

<details>
<summary><b>📚 Cadastros base e histórico</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| GET/POST | `/professores` | Lista / cadastra docentes |
| GET/PUT/DELETE | `/professores/{id}` | Detalha / edita / remove |
| GET/POST | `/disciplinas` | Lista / cadastra disciplinas |
| GET | `/disciplinas/codigo/{codigo}` | Busca por código (ex.: `PPGI 001`) |
| GET/PUT/DELETE | `/disciplinas/{id}` | Detalha / edita / remove |
| POST | `/historico-disciplinas` | Lança disciplina cursada. **Aplica a RN04**: se o discente ATIVO atingir um critério de desligamento, o status muda automaticamente |
| GET | `/historico-disciplinas/estudante/{id}` | Histórico do discente |
| PUT/DELETE | `/historico-disciplinas/{id}` | Atualiza conceito/status (**reaplica a RN04**) / remove |

</details>

<details>
<summary><b>📥 Importação de discentes (SIGAA)</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| POST | `/importacao/discentes-basico/preview` | `multipart/form-data` com `arquivo` (.csv) e `id_semestre`. Classifica as linhas em **novos**, **já cadastrados** e **com erro**; não grava nada |
| POST | `/importacao/discentes-basico/confirmar` | Recebe os itens aprovados na prévia e cadastra um a um (com dissertação, qualificação e defesa). Matrículas já existentes são ignoradas; erros isolados não derrubam o lote |

Colunas obrigatórias do CSV: `Matrícula`, `Nome`, `Curso`, `Status` (acentos e maiúsculas são normalizados; nomes viram *Title Case*; só cursos de Informática são aceitos).

</details>

<details>
<summary><b>📝 Requisitos obrigatórios</b></summary>

| Recurso | Prefixo | Rotas |
| :-- | :-- | :-- |
| Proficiência | `/proficiencia` | `POST`, `GET`, `GET /{id}`, `GET /estudante/{id}`, `PUT /{id}`, `DELETE /{id}` |
| Estágio docência | `/estagios` | idem |
| Artigos | `/artigos` | idem |
| Dissertações | `/dissertacoes` | idem |

</details>

<details>
<summary><b>🎯 Qualificação, defesa e prorrogações</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| POST/GET | `/qualificacoes` | Cria / lista |
| GET | `/qualificacoes/estudante/{id}` | Por discente |
| PUT | `/qualificacoes/{id}` | Atualiza. **Enviar `status_qualificacao` = `APROVADO`/`REPROVADO` dispara as regras do Regimento** e exige ≥ 12 créditos (RN06, senão `422` sem gravar nada) |
| POST/GET | `/defesas` | Cria / lista |
| GET | `/defesas/dissertacao/{id}` · `/defesas/estudante/{id}` | Por dissertação / discente |
| PUT | `/defesas/{id}` | Atualiza. **Enviar `conceito_defesa` dispara os prazos de versão final**; valida a janela de 30 dias da banca |
| POST/GET | `/prorrogacoes` | Cria / lista (já **recalcula prazos** do aluno). `quantidade_meses` de 1 a 6 (RN07, senão `422`) |
| GET | `/prorrogacoes/estudante/{id}` | Por discente |
| PUT/DELETE | `/prorrogacoes/{id}` | Atualiza resultado / remove (**recalcula prazos**) |

</details>

<details>
<summary><b>🗓️ Configurações (calendário, prazos e gatilhos)</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| GET/POST | `/configuracoes/semestres` | Semestres letivos |
| GET/PUT | `/configuracoes/semestres/{id}` | Detalha / atualiza |
| GET/POST | `/configuracoes/suspensoes` | Greves e suspensões (**recalcula prazos globais**). Se `dias_suspensos` não vier, é calculado (início e fim contam: 01–20/11 = 20 dias); fim anterior ao início → `422` |
| GET/PUT/DELETE | `/configuracoes/suspensoes/{id}` | Idem |
| GET/POST | `/configuracoes/prazos` | Tipos de prazo |
| GET/PUT | `/configuracoes/prazos/{id}` | Detalha / atualiza |
| DELETE | `/configuracoes/prazos/{id}` | 🔒 Somente `ADMIN` |
| GET | `/configuracoes/gatilhos?id_tipo_prazo=` | Gatilhos de um tipo de prazo |
| POST | `/configuracoes/gatilhos` | Novo gatilho (dias + template) |
| GET/PUT | `/configuracoes/gatilhos/{id}` | Detalha / atualiza |
| DELETE | `/configuracoes/gatilhos/{id}` | 🔒 Somente `ADMIN` |

</details>

<details>
<summary><b>✅ Aptidão para defesa</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| GET | `/aptidao/estudante/{id}` | Checklist completo + lista de pendências detalhadas |

Exemplo de resposta:

```json
{
  "id_estudante": 2,
  "apto_para_defesa": false,
  "detalhe_creditos": {
    "total_valido": 20, "basicas": 8, "eletivas": 12,
    "topicos_especiais": 0, "estudo_dirigido": 0,
    "requisito_obrigatorias_cumprido": true
  },
  "requisitos": {
    "creditos": false, "proficiencia": true, "estagio_docencia": true,
    "qualificacao": true, "artigo": true
  },
  "pendencias_detalhadas": ["Créditos insuficientes: 20/24."]
}
```

</details>

<details>
<summary><b>🔔 Alertas e histórico</b></summary>

| Método | Rota | Descrição |
| :-: | :-- | :-- |
| GET | `/alertas/pendentes?data_referencia=` | Roda o motor e lista alertas pendentes (**não envia nada**). `data_referencia` simula outra data |
| POST | `/alertas/minutas/preview` | Gera as minutas dos alertas selecionados para revisão |
| POST | `/alertas/disparar/individual` | Envia um alerta revisado e grava o histórico (`201`) |
| POST | `/alertas/disparar/lote` | Valida o lote, responde `202` e envia em *background* |
| GET | `/historico-alertas` | Auditoria paginada (filtros: discente, gatilho, status, período) |
| POST | `/historico-alertas/{id}/reenviar` | Reprocessa um envio com status `FALHA` |

</details>

---

## 📏 Regras de negócio implementadas

As regras vêm do **Regimento do PPGI** e estão concentradas em `back-end/services/`.

### 🧮 Prazos regimentais

Ao cadastrar um discente, o sistema cria a **dissertação**, a **qualificação** e a **defesa**, calculando os prazos a partir do início real do semestre de ingresso:

```text
Prazo qualificação = início + 17 meses   (+ prorrogações deferidas + dias de suspensão)
Prazo defesa       = início + 23 meses   (+ prorrogações deferidas + dias de suspensão)
```

A soma de meses respeita o último dia do mês (`31/08 + 6 meses → 28/02` ou `29/02` em ano bissexto), sem o erro do `30 × meses`.

```mermaid
flowchart TD
    A[Gatilho: prorrogação criada/alterada/removida<br/>ou suspensão criada/alterada/removida] --> B{Estudante ATIVO<br/>e com data_inicio?}
    B -- não --> Z[Nada a recalcular]
    B -- sim --> C["Soma prorrogações DEFERIDAS<br/>por tipo (qualificação / defesa)"]
    C --> D["Soma dias de suspensões aplicáveis<br/>(aluno já ingressado e prazo ainda não vencido)"]
    D --> E[Atualiza prazo_maximo_qualificacao<br/>e prazo_maximo_defesa]
```

> Suspensões e prorrogações são **recalculadas do zero** a cada gatilho, evitando contagem dupla.

### 🎓 Qualificação (Art. 23)

| Resultado | Efeito |
| :-- | :-- |
| `APROVADO` | Status `APROVADO` (qualificação concluída) |
| `REPROVADO` (1ª tentativa) | `tentativa = 2`, status `AGUARDANDO_NOVA_BANCA`, **novo prazo de 3 meses** |
| `REPROVADO` (2ª tentativa) | `REPROVADO_DEFINITIVO` e discente **DESLIGADO** |

> **RN06 — pré-requisito:** o resultado (aprovado ou reprovado) só é aceito se o discente tiver **no mínimo 12 créditos** em disciplinas. Caso contrário a API responde `422` e **nada é gravado**. Ajustar só a data da banca continua permitido.

### ⏳ Prorrogações (RN07)

- Cada pedido pode ter de **1 a 6 meses** (a API recusa valores maiores com `422`).
- Podem existir vários pedidos; só os `DEFERIDO` entram no cálculo.
- A prorrogação da qualificação **não** altera o prazo da defesa (cada tipo é somado separadamente).

### 📉 Desligamento por rendimento (RN04)

Depois de cada lançamento no histórico de disciplinas, o sistema verifica três critérios e, se algum se aplicar a um discente `ATIVO`, altera o status:

| Critério | Exemplo |
| :-- | :-- |
| Conceito **D** duas vezes na mesma disciplina | PPGI 002 com D em 2025.1 e 2025.2 |
| Dois conceitos **D** no mesmo período letivo | D em duas disciplinas de 2026.1 |
| Reprovações somando **30% dos 24 créditos** (≥ 7,2 → duas disciplinas de 4 créditos) | Duas reprovações de 4 créditos |

O status aplicado é definido por `STATUS_APLICADO` em `services/rendimento_service.py` (hoje `DESLIGADO`; pode ser `PROCESSO_DESLIGAMENTO` se a coordenação preferir confirmar antes).

### 🛡️ Defesa (Art. 37 e 40)

| Regra | Efeito |
| :-- | :-- |
| Solicitação → realização | A defesa deve ocorrer em **no máximo 30 dias** após a solicitação de homologação da banca |
| `APROVADO` | `AGUARDANDO_VERSAO_FINAL` com **30 dias** para correções |
| `APROVADO_CONDICIONALMENTE` | `AGUARDANDO_VERSAO_FINAL` com **60 dias** |
| `REPROVADO` | `REPROVADO_DEFINITIVO` e discente **DESLIGADO** |
| Versão final fora do prazo | `verificar_vencimento_entregas_finais()` marca `REPROVADO_POR_PRAZO` e desliga *(rotina pensada para cron — ainda não agendada)* |

### ✅ Checklist de aptidão para a defesa

```mermaid
flowchart LR
    S([Discente]) --> C1{"Créditos<br/>≥ 24 · básicas ≥ 4 · eletivas ≥ 4<br/>(tópicos ≤ 8 · estudo dirigido ≤ 4)"}
    S --> C2{"Disciplinas obrigatórias<br/>≥ 1 do Grupo 1<br/>≥ 2 nos Grupos 1–3"}
    S --> C3{"Proficiência<br/>ENTREGUE e consolidada no SIGAA"}
    S --> C4{"Estágio docência<br/>relatório APROVADO"}
    S --> C5{"Qualificação<br/>APROVADA"}
    S --> C6{"Artigo aprovado<br/>pelo colegiado · Qualis ≥ B2"}
    C1 & C2 & C3 & C4 & C5 & C6 --> R{{"✅ Apto para defesa"}}
```

### 📋 Cobertura das regras de negócio (documento de requisitos)

| Regra | Descrição | Status |
| :-- | :-- | :-: |
| RN01 | Duração máxima de 24 meses (prazos de qualificação/defesa) | 🟡 máximo coberto; **mínimo de 12 meses não é validado** |
| RN02 | 24 créditos, mínimos e tetos por natureza | ✅ (`/aptidao`) |
| RN03 | Aprovação com conceito A/B/C e 75% de frequência | 🟡 conceito/status registrados; **frequência não é modelada** |
| RN04 | Desligamento por rendimento | ✅ |
| RN05 | Estágio de docência obrigatório (1 semestre, 3 h/aula semanais) | 🟡 proposta/relatório controlados; **carga horária não validada** |
| RN06 | 12 créditos antes da qualificação | ✅ |
| RN07 | Prorrogação de até 6 meses, sem afetar a defesa | ✅ |
| RN08 | Uma repetição da qualificação, em até 3 meses | ✅ |
| RN09 | Checklist da defesa (créditos, proficiência, estágio, qualificação, artigo) | 🟡 coberto; **1º autor do artigo não é registrado** (Qualis mínimo fixo em B2) |
| RN10 | Homologação da banca (defesa em até 30 dias do pedido) | ✅ |
| RN11 | 30 dias para correções após aprovação | ✅ |
| RN12 | 60 dias após aprovação condicional; descumprimento reprova | 🟡 prazo aplicado; **a verificação de vencimento ainda não está agendada** |
| RN13 | Reprovação na defesa desliga o discente | ✅ |

---

## 🔔 Motor de alertas

O fluxo foi desenhado para que **nenhum e-mail saia sem revisão humana** e **ninguém receba o mesmo aviso duas vezes**.

```mermaid
flowchart TD
    A["1️⃣ GET /alertas/pendentes<br/>Varredura: gatilhos ativos × discentes elegíveis"] --> B["2️⃣ POST /alertas/minutas/preview<br/>Gera minuta: destinatário, CC, assunto, corpo, avisos"]
    B --> C{"Secretaria revisa<br/>e edita o texto"}
    C -- "um aluno" --> D["3️⃣a POST /alertas/disparar/individual"]
    C -- "vários" --> E["3️⃣b POST /alertas/disparar/lote<br/>202 Accepted → background"]
    D --> F["📧 E-mail (SMTP)"]
    E --> F
    F --> G[("historico_alertas_enviados<br/>ENVIADO ou FALHA<br/>+ assunto e corpo gravados")]
    G -- "status FALHA" --> H["POST /historico-alertas/{id}/reenviar"]
    H --> F
```

### Como a varredura decide quem entra na lista

1. Cada **tipo de prazo** (`QUALIFICACAO`, `HOMOLOGACAO_BANCA`, `DEFESA`, `VERSAO_FINAL_DEFESA`, `DIPLOMA_POS_DEFESA`, `CONCLUSAO_SIGAA`) possui um **extrator** que descobre a data-limite do aluno (ou `None` se o prazo não se aplica).
2. Para cada aluno e tipo de prazo, considera-se **apenas o gatilho mais próximo do prazo** (menor `dias_antecedencia` com `dias_restantes ≤ dias_antecedencia`, inclusive vencidos). Isso evita mandar "faltam 6 meses" quando só restam 4 dias.
3. Se esse gatilho já tem registro **`ENVIADO`**, o alerta não aparece (**anti-spam**).
4. A lista é ordenada do mais urgente ao menos urgente.

| Urgência | Dias restantes |
| :-: | :-- |
| 🔴 `CRITICO` | ≤ 7 (inclui vencidos) |
| 🟡 `ATENCAO` | 8 a 30 |
| 🟢 `PREVENTIVO` | > 30 |

### Gatilhos padrão

| Prazo | Avisos (dias antes) |
| :-- | :-- |
| Exame de Qualificação | 90 · 30 · 0 |
| Solicitação de Banca | 45 · 35 |
| Defesa de Dissertação | 180 · 90 · 30 |
| Correções pós-defesa | 15 · 5 |
| Processo de Diploma | 30 · 10 |

Tudo é editável em `/configuracoes/prazos` e `/configuracoes/gatilhos`. O tipo `CONCLUSAO_SIGAA` tem extrator de data, mas **não é criado por padrão**: cadastre-o (e seus gatilhos) se quiser alertar o prazo de conclusão do SIGAA.

> ⚠️ **Não escreva números fixos nos textos** ("faltam 30 dias"). O gatilho dispara sempre que `dias_restantes ≤ dias_antecedencia`, inclusive em alertas atrasados, então o número real quase nunca é o do gatilho. Use `{situacao_prazo}` e `{data_limite}`: o assunto e o corpo do e-mail passam a dizer a mesma coisa. Os textos padrão (em `db/init_database.py`) já seguem essa regra.

### Minutas e variáveis de template

O e-mail é sempre **saudação fixa + texto do gatilho + encerramento fixo**. A Secretaria edita só o miolo, usando variáveis entre chaves:

| Variável | Conteúdo |
| :-- | :-- |
| `{nome_discente}` · `{matricula}` | Dados do discente |
| `{nome_prazo}` | Ex.: "Exame de Qualificação" |
| `{data_limite}` | `DD/MM/AAAA` |
| `{dias_restantes}` | Número (negativo se vencido) |
| `{situacao_prazo}` | "vence em 5 dias", "vence hoje", "venceu há 3 dias" |
| `{orientador}` · `{coorientadores}` · `{lista_orientadores}` | Docentes vinculados |
| `{titulo_dissertacao}` | Título ou "Não informado" |

Exemplo de gatilho:

```text
Urgente: faltam {dias_restantes} dias para o prazo de {nome_prazo} ({data_limite}).
```

- Variáveis desconhecidas **não quebram** a minuta: geram um *aviso* para a Secretaria.
- O corpo é convertido para HTML de forma segura (`html.escape`), e o e-mail leva as duas versões (texto + HTML).
- **CC automático:** orientador principal + coorientadores com e-mail válido, menos os ignorados (`ignorar_cc_ids`), mais os adicionais (`cc_adicionais`). A lista usada fica gravada no histórico.

### Disparo em lote

- Itens inválidos (repetidos, inexistentes, já enviados, discente sem e-mail) são **recusados na hora** e devolvidos com o motivo.
- Os aceitos são processados em *background* com **sessão própria**; a falha de um item registra `FALHA` só para ele e **não interrompe o resto**.

---

## 🗃️ Modelo de dados

```mermaid
erDiagram
    USUARIOS ||--o{ USUARIOS_PERFIS : possui
    PERFIS ||--o{ USUARIOS_PERFIS : concede
    USUARIOS ||--o{ SESSIONS_REFRESH_TOKENS : abre

    SEMESTRES_LETIVOS ||--o{ ESTUDANTES : "ingresso"
    SEMESTRES_LETIVOS ||--o{ SUSPENSOES_CALENDARIO : sofre

    ESTUDANTES ||--o{ ESTUDANTES_ORIENTADORES : tem
    PROFESSORES ||--o{ ESTUDANTES_ORIENTADORES : orienta

    ESTUDANTES ||--o{ HISTORICO_DISCIPLINAS : cursa
    DISCIPLINAS ||--o{ HISTORICO_DISCIPLINAS : "é cursada em"
    ESTUDANTES ||--o{ ESTAGIOS_DOCENCIA : realiza
    ESTUDANTES ||--o{ PROFICIENCIAS : comprova
    ESTUDANTES ||--o{ SUBMISSOES_ARTIGOS : submete
    ESTUDANTES ||--o{ PRORROGACOES_HISTORICO : solicita

    ESTUDANTES ||--o| DISSERTACOES : desenvolve
    DISSERTACOES ||--o{ QUALIFICACOES : "passa por"
    DISSERTACOES ||--o{ DEFESAS : "culmina em"

    TIPOS_PRAZOS ||--o{ GATILHOS_ALERTAS : "configura"
    GATILHOS_ALERTAS ||--o{ HISTORICO_ALERTAS_ENVIADOS : dispara
    ESTUDANTES ||--o{ HISTORICO_ALERTAS_ENVIADOS : recebe

    ESTUDANTES {
        int id_estudante PK
        string matricula UK
        string nome_discente
        enum status_atual
        int id_semestre FK
        bool eh_bolsista
        date prazo_conclusao_sigaa
        string email UK
    }
    DEFESAS {
        int id_defesa PK
        int id_dissertacao FK
        date prazo_maximo_defesa
        string status_homologacao_banca
        string status_defesa
        string conceito_defesa
        date prazo_versao_final
        date prazo_limite_processo_diploma
        string status_processo_diploma
    }
    QUALIFICACOES {
        int id_qualificacao PK
        int id_dissertacao FK
        date prazo_maximo_qualificacao
        string status_qualificacao
        int tentativa
        date data_realizacao
    }
```

### Destaques de modelagem

- **Orientação N:N** (`estudantes_orientadores`): um discente pode ter vários docentes, mas um **índice único parcial** garante **no máximo um orientador principal** (`ORIENTADOR`); os demais são `COORIENTADOR`.
- **Dissertação 1:1** com o estudante, marcando o início da contagem de prazos.
- **Qualificações** guardam a `tentativa` (1ª ou 2ª após reprovação).
- **Defesas** cobrem 3 fases: homologação da banca → realização/conceito → processo de diploma.
- **Alertas modulares:** `tipos_prazos` (1) → `gatilhos_alertas` (N) → `historico_alertas_enviados`, que também guarda assunto e corpo para **auditoria e reenvio**.
- **Resumo do dashboard calculado dinamicamente**, sem duplicar dados (ex.: estágio "CUMPRIU" quando o relatório está `APROVADO`).

### Enums de domínio principais

| Enum | Valores |
| :-- | :-- |
| Status do estudante | `ATIVO`, `TRANCADO`, `PROCESSO DE DESLIGAMENTO`, `DESLIGADO`, `PÓS DEFESA`, `TITULADO` |
| Natureza da disciplina | `BASICAS`, `ELETIVAS`, `TOPICOS_ESPECIAIS`, `ESTUDO_DIRIGIDO`, `DOCENCIA` |
| Status da defesa | `PENDENTE`, `EM_HOMOLOGACAO`, `DEFENDIDA`, `AGUARDANDO_VERSAO_FINAL`, `CONCLUIDO`, `CANCELADO`, `REPROVADO_DEFINITIVO`, `REPROVADO_POR_PRAZO` |
| Status da qualificação | `PENDENTE`, `APROVADO`, `REPROVADO`, `DISPENSA`, `AGUARDANDO_NOVA_BANCA`, `REPROVADO_DEFINITIVO`, `REPROVADO_POR_PRAZO` *(este último é da defesa — ver pontos de atenção)* |
| Conceito de defesa | `APROVADO`, `APROVADO_CONDICIONALMENTE`, `REPROVADO` |
| Resultado de prorrogação | `DEFERIDO`, `INDEFERIDO`, `EM ANÁLISE` |
| Qualis | `A1`–`A4`, `B1`–`B5`, `C` |

---

## 🧪 Dados de demonstração (mock)

`python -m db.populate_mock` cria **9 discentes** que exercitam as regras reais do sistema (os prazos **não** são digitados à mão: são recalculados pelo `prazos_service`). Os dados respeitam RN04, RN06 e RN07. Data de referência: **30/11/2026**.

| Cenário | O que demonstra |
| :-- | :-- |
| Ana — ingressante recente, 1 coorientador | Cursando disciplinas; qualificação `PENDENTE`; SIGAA vazio |
| Bruno — reta final, banca solicitada | Defesa prorrogada em 6 meses; 2 coorientadores; apto para a defesa |
| Carla — titulada | Marcos concluídos: prazos congelados, sem alertas |
| Diego — reprovado na 1ª qualificação, aprovado na 2ª | Fluxo de tentativa 2; falta artigo; alerta com status `FALHA` |
| Elisa — desligada | Conceito D duas vezes (RN04) + reprovação definitiva |
| Gustavo — qualificação vence em ~12 dias | Prorrogação de 4 meses deferida + novo pedido em análise; alerta pendente |
| Helena — ingressou depois das greves | **Não** recebe dias extras |
| Igor — pós-defesa condicional | Aguardando versão final (60 dias); alertas de versão final e diploma |
| Joana — atrasada | Ingressou antes da greve (**+45 dias**) e ainda assim está com a defesa vencida: alerta `CRITICO` |

Use `GET /alertas/pendentes?data_referencia=2026-11-30` para ver o motor em ação com a data de referência dos mocks.

---

## 🗺️ Estado atual e roadmap

**✅ Entregue (back-end)**
- [x] Autenticação JWT + RBAC + refresh tokens persistidos
- [x] CRUDs de estudantes, professores, disciplinas, histórico, requisitos e marcos
- [x] Cálculo de prazos com prorrogações e suspensões
- [x] Regras de banca (qualificação e defesa)
- [x] Aptidão para defesa
- [x] Motor de alertas, minutas, disparo individual/lote, reenvio e auditoria
- [x] Envio SMTP com modo console e redirecionamento de testes
- [x] Importação de discentes via CSV do SIGAA (prévia + confirmação)
- [x] Renovação de sessão (`POST /auth/refresh`)
- [x] Front-end Vue com rotas protegidas por perfil, endereço da API por `VITE_API_URL` e renovação automática de token
- [x] Regras RN04 (rendimento), RN06 (12 créditos) e RN07 (prorrogação ≤ 6 meses)
- [x] Validação e cálculo automático de `dias_suspensos`
- [x] Textos de alerta com variáveis e `init_database` idempotente

**🚧 Em andamento / próximos passos**
- [ ] Importação de PDF do SIGAA (o CSV já está pronto)
- [ ] Endpoint de dashboard consolidado por aluno (`GET /dashboard/aluno/{id}`) e card de "Ações necessárias" (alunos sem orientador/prazos)
- [ ] Agendamento (cron) do envio automático e da rotina de vencimento de versão final
- [ ] Relatórios CAPES e de docentes
- [ ] Testes automatizados (`pytest`) e CI (GitHub Actions) com build e lint do front-end
- [ ] Segredos por variável de ambiente (`SECRET_KEY`, senhas iniciais, CORS)
- [ ] Regras parciais: duração mínima (RN01), frequência (RN03), carga horária (RN05), 1º autor (RN09)
- [ ] Migrações com Alembic

**🔭 Futuro**
- [ ] Portal do aluno (upload de comprovantes)
- [ ] Gestão de egressos
- [ ] Apoio ao recredenciamento docente
- [ ] Hospedagem acordada com a direção do IC

---

## ⚠️ Pontos de atenção conhecidos

Itens identificados na revisão do código e confirmados com testes de integração; bons candidatos a *good first issues*:

| # | Ponto | Onde |
| :-: | :-- | :-- |
| 1 | `SECRET_KEY` e as senhas iniciais (`senha123`) estão fixas no código — ler de variável de ambiente antes de qualquer deploy | `security.py`, `db/init_database.py` |
| 2 | `back-end/dados/database_ppgi.db` está versionado no Git. Remova-o do índice (`git rm --cached`) e adicione `dados/*.db` ao `.gitignore`; cada pessoa gera o seu com `init_database` (o arquivo contém dados de desenvolvimento e tokens de sessão) | repositório |
| 3 | O CORS aceita só `localhost:5173` (fixo). Em produção, leia as origens permitidas de uma variável de ambiente | `main.py` |
| 4 | `codigo_disciplina` não é `UNIQUE` no banco (a API devolve 409 em duplicatas, mas o banco não impede) | `db/models.py` |
| 5 | `verificar_vencimento_entregas_finais()` existe, mas nada agenda sua execução (RN12) | `services/resultado_bancas_service.py` |
| 6 | Constantes de prazo valem **17/23** meses, mas o docstring de `calcular_prazos_iniciais` cita 18/24 | `services/academic_tracking_service.py` |
| 7 | RN04: confirmar com a coordenação o status aplicado (`STATUS_APLICADO`) e a leitura de "30% dos créditos"; a resposta da API não informa que houve desligamento (só o log) | `services/rendimento_service.py` |
| 8 | A pasta `docs/` citada neste README não existe no repositório e os documentos originais estão **desatualizados** (ex.: `id_orientador` em `ESTUDANTES`, hoje N:N; `/auth/me` e `/dashboard` não existem) | `docs/` |
| 9 | `SubmissaoArtigo.qualis` (`String(2)`) e `tipo` (`String(10)`) são menores que alguns valores dos enums (ex.: `CAPÍTULO DE LIVRO`); o SQLite não impõe o limite, outros bancos impõem | `db/models.py` |
| 10 | `npm run lint` aponta erros (variáveis não usadas em `catch (erro)`, parâmetro `from` em `router.beforeEach`, fallback `?? {}` desnecessário em `api.js`) | `front-end/src/` |
| 11 | `StatusQualificacao.REPROVADO_POR_PRAZO` não é usado pela qualificação (o valor pertence à defesa, que já o tem em `StatusDefesa`); remova-o do enum e de `STATUS_QUALIFICACAO_ENCERRADA` | `db/enumStatus.py`, `services/prazos_service.py` |
| 12 | Não há testes automatizados nem CI. Aviso de depreciação do Starlette: `HTTP_422_UNPROCESSABLE_ENTITY` → `HTTP_422_UNPROCESSABLE_CONTENT` | repositório |

---

## 🤝 Como contribuir

1. **Faça um fork** e crie uma branch descritiva:
   ```bash
   git checkout -b feat/importacao-sigaa
   ```
2. Siga as **convenções do projeto**:
   - **Rotas** só tratam HTTP; **regras de negócio** vão em `services/`; **acesso a dados** em `db/`.
   - Serviços **não** levantam `HTTPException` — use exceções de domínio e traduza na rota.
   - Nomes em **português**; funções CRUD no padrão `criar_`, `buscar_`/`obter_`, `listar_`, `atualizar_`, `deletar_`.
   - Use `model_dump(exclude_unset=True)` em atualizações parciais.
   - Proteja novas rotas com `Depends(autorizar(PERFIS_GESTAO))`.
   - **Front-end:** use sempre `apiFetch` (nunca `fetch` com URL fixa) e o endereço vem de `API_URL` (`VITE_API_URL`).
   - **Regras do Regimento** ficam em constantes nomeadas no serviço (`MINIMO_CREDITOS_PARA_QUALIFICACAO`, `STATUS_APLICADO`...), com o número da RN no comentário.
   - Mensagens de commit no padrão `feat:`, `fix:`, `refactor:`, `docs:`.
3. **Para adicionar um novo recurso:** modelo em `db/models.py` → schemas em `schemas.py` → CRUD em `db/` → router em `rotas/` → registre em `main.py`.
4. **Para um novo tipo de prazo com alerta:** cadastre o `TipoPrazo`, crie o extrator de data em `alerta_scanner_service.EXTRATORES_DATA` e adicione os gatilhos.
5. **Alterou o modelo?** O projeto não usa Alembic: crie um script de migração pontual como `db/migrar_historico_alertas.py` (idempotente) ou recrie o banco em desenvolvimento.
6. **Antes do Pull Request:** suba a API (`uvicorn main:app --reload`) e teste as rotas alteradas no Swagger; no front-end, rode `npm run build` e `npm run lint`.
7. Abra um **Pull Request** para a branch `dev` descrevendo o que mudou e como testar.

---

## 👥 Equipe

| Nome | Papel |
| :-- | :-- |
| **João Felipe Brandão Jatobá** | Responsável técnico / Back-end |
| **Elis Eduarda Siqueira Tenório** | Desenvolvimento |
| **Gabriella Alves Salvador** | Desenvolvimento |

**Cliente:** Secretaria do PPGI — Instituto de Computação, UFAL.

---

<div align="center">

Feito com 💙 no **Instituto de Computação da UFAL** · Maceió, Alagoas

</div>
