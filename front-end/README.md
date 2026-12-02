# 🖥️ Front-end — Plataforma de Acompanhamento PPGI

Aplicação **Vue 3** (Vite, Pinia, Vue Router, Tailwind CSS 4) usada pela Secretaria e pela Coordenação. A visão geral do projeto está no [README principal](../README.md).

## Requisitos

- Node.js **22.18+** ou **24.12+** (exigido pelo `engines` do `package.json`)
- Back-end rodando (veja `back-end/README.md`)

## Primeira execução

```bash
cp .env.example .env               # Windows: copy .env.example .env
npm install
npm run dev                        # http://localhost:5173
```

### Variável de ambiente

| Variável | Padrão | Uso |
| :-- | :-- | :-- |
| `VITE_API_URL` | `http://localhost:8000` | Endereço da API |

- Só variáveis com prefixo `VITE_` chegam ao navegador.
- O valor é **gravado no build**: em produção, defina-o **antes** do `npm run build`.
- Reinicie o `npm run dev` depois de mudar o `.env`.

## Scripts

| Comando | O que faz |
| :-- | :-- |
| `npm run dev` | Servidor de desenvolvimento |
| `npm run build` | Build de produção (`dist/`) |
| `npm run preview` | Serve o build localmente |
| `npm run lint` | oxlint + ESLint (com `--fix`) |
| `npm run format` | Prettier em `src/` |

## Estrutura

```text
src/
├── services/api.js     # API_URL e apiFetch (token + renovação automática)
├── stores/auth.js      # sessão (token, usuário, perfis)
├── router/index.js     # rotas e guarda por perfil
├── layouts/            # DefaultLayout (menu, logout)
├── views/              # telas (Dashboard, Estudantes, Alertas, Importação...)
└── components/         # cards, modais e peças reutilizáveis
```

## Como chamar a API

**Use sempre `apiFetch`**, nunca `fetch` com URL fixa:

```js
import { API_URL as api, apiFetch } from '@/services/api'

const resposta = await apiFetch(`${api}/estudantes?limit=50`)
const dados = await resposta.json()
```

O `apiFetch` envia o `Authorization`; se a API responder `401`, chama `POST /auth/refresh` **uma vez** (mesmo com várias requisições simultâneas), repete a chamada original e, se a renovação falhar, limpa a sessão e leva ao `/login`.

Exceções que usam `fetch` direto: **login** (um 401 ali significa senha errada) e **logout**.

Para enviar arquivos (`FormData`), não defina `Content-Type`: o navegador monta o `multipart` sozinho.

## Telas

| Rota | Tela | Perfis |
| :-- | :-- | :-- |
| `/login` | Autenticação | todos |
| `/dashboard` | Painel da Secretaria | gestão |
| `/estudantes`, `/estudantes/:id` | Lista e detalhe do discente | gestão |
| `/importacao` | Upload do CSV do SIGAA (prévia + confirmação) | gestão |
| `/central-alertas`, `/alertas` | Fila de pendências, minutas e histórico | gestão |
| `/semestres`, `/suspensoes`, `/configuracoes` | Calendário, greves e réguas de alerta | gestão |
| `/professores`, `/disciplinas` | Cadastros base | gestão |

*gestão = SECRETARIA, COORDENACAO e ADMIN.*

## Problemas comuns

| Sintoma | Causa provável |
| :-- | :-- |
| Todas as chamadas falham com erro de rede | API fora do ar, `VITE_API_URL` errada ou `.env` alterado sem reiniciar o `npm run dev` |
| Erro de CORS no console | Origem do front diferente de `localhost:5173`/`127.0.0.1:5173` (veja `allow_origins` em `back-end/main.py`) |
| Volta para o login sozinho | Refresh token expirado (7 dias) ou revogado pelo logout |
| `npm install` recusa a versão | Node abaixo de 22.18 |
