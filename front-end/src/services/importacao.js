// Funções da tela de importação de discentes (arquivo CSV do SIGAA).
// - GET  /configuracoes/semestres                  → semestres letivos (período de ingresso)
// - POST /importacao/discentes-basico/preview      → analisa o arquivo (não grava nada)
// - POST /importacao/discentes-basico/confirmar    → cadastra os novos aprovados
import { useAuthStore } from '../stores/auth'
import { previaImportacaoMock, criarConfirmacaoMock } from '../mocks/importacaoMock'

const api = 'http://localhost:8000'

// TEMPORÁRIO: enquanto for true, a análise e a confirmação devolvem os dados de exemplo
// (mocks/importacaoMock.js), porque as rotas da PAP-36 ainda não estão na dev.
// Quando chegarem, apagar esta linha e o mock.
export const usandoDadosDeExemplo = true

// Simula o tempo de resposta do servidor, para a tela mostrar "Analisando..." e "Cadastrando...".
function esperar(milissegundos) {
  return new Promise((resolver) => setTimeout(resolver, milissegundos))
}

function cabecalho() {
  const authStore = useAuthStore()
  return { Authorization: `Bearer ${authStore.token}` }
}

async function lerDetalhe(resposta) {
  try {
    const dados = await resposta.json()
    return typeof dados?.detail === 'string' ? dados.detail : ''
  } catch {
    return '' // a resposta não veio em JSON
  }
}

export async function buscarSemestres() {
  let resposta
  try {
    resposta = await fetch(`${api}/configuracoes/semestres`, { headers: cabecalho() })
  } catch {
    throw new Error('Não foi possível conectar ao servidor.')
  }

  if (resposta.status === 401) throw new Error('Sua sessão expirou. Saia e entre de novo.')
  if (resposta.status === 403) throw new Error('Você não tem permissão para importar discentes.')
  if (!resposta.ok) throw new Error('Não foi possível carregar os semestres.')

  const dados = await resposta.json()
  return Array.isArray(dados) ? dados : []
}

// Manda o arquivo e o semestre para o back analisar. Nada é gravado no banco nesta etapa.
// Devolve os totais e as listas novos, ja_cadastrados e com_erro.
export async function analisarArquivoDiscentes(arquivo, idSemestre) {
  if (usandoDadosDeExemplo) {
    await esperar(600)
    return structuredClone(previaImportacaoMock)
  }

  // FormData = o "pacote" do multipart/form-data, que leva o arquivo e os campos juntos.
  const pacote = new FormData()
  pacote.append('arquivo', arquivo)
  pacote.append('id_semestre', String(idSemestre))

  let resposta
  try {
    // Sem 'Content-Type' de propósito: o navegador monta o multipart/form-data sozinho.
    resposta = await fetch(`${api}/importacao/discentes-basico/preview`, {
      method: 'POST',
      headers: cabecalho(),
      body: pacote,
    })
  } catch {
    throw new Error('Não foi possível conectar ao servidor. Confira sua conexão e tente de novo.')
  }

  if (resposta.ok) return resposta.json()

  const detalhe = await lerDetalhe(resposta)
  if (resposta.status === 401) throw new Error('Sua sessão expirou. Saia e entre de novo.')
  if (resposta.status === 403) throw new Error('Você não tem permissão para importar discentes.')
  if (resposta.status === 404) {
    // "Not Found" é a resposta padrão do FastAPI quando a rota não existe.
    if (!detalhe || detalhe === 'Not Found') {
      throw new Error('A análise de arquivos ainda não está disponível no servidor.')
    }
    throw new Error(detalhe) // ex.: semestre não encontrado
  }
  if (resposta.status === 413) throw new Error('O arquivo é grande demais para ser enviado.')
  if (resposta.status === 422) {
    throw new Error(
      detalhe ||
        'O arquivo ou o semestre não foram aceitos. Confira se o arquivo é o CSV exportado do SIGAA.',
    )
  }
  throw new Error(detalhe || 'Não foi possível analisar o arquivo. Tente de novo em instantes.')
}

// Cadastra os novos aprovados na pré-visualização.
// O back confere de novo cada matrícula antes de gravar: quem já existir é ignorado (nunca duplica),
// então tentar de novo depois de um erro de conexão é seguro.
// Devolve { inseridos, ignorados_ja_existentes, erros_execucao: [{ matricula, motivo_erro }] }.
export async function confirmarImportacao(idSemestre, novos) {
  const itens = novos.map(({ linha, matricula, nome, status_atual }) => ({
    linha,
    matricula,
    nome,
    status_atual,
  }))

  if (usandoDadosDeExemplo) {
    await esperar(900)
    return criarConfirmacaoMock(itens)
  }

  let resposta
  try {
    resposta = await fetch(`${api}/importacao/discentes-basico/confirmar`, {
      method: 'POST',
      headers: { ...cabecalho(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ id_semestre: Number(idSemestre), itens }),
    })
  } catch {
    throw new Error(
      'Não foi possível conectar ao servidor. Pode tentar de novo: quem já tiver sido cadastrado é ignorado.',
    )
  }

  if (resposta.ok) return resposta.json()

  const detalhe = await lerDetalhe(resposta)
  if (resposta.status === 401) throw new Error('Sua sessão expirou. Saia e entre de novo.')
  if (resposta.status === 403) throw new Error('Você não tem permissão para importar discentes.')
  if (resposta.status === 404) {
    if (!detalhe || detalhe === 'Not Found') {
      throw new Error('O cadastro em lote ainda não está disponível no servidor.')
    }
    throw new Error(detalhe) // ex.: semestre não encontrado
  }
  if (resposta.status === 422) {
    throw new Error(detalhe || 'Os dados enviados não foram aceitos pelo servidor.')
  }
  throw new Error(detalhe || 'Não foi possível concluir o cadastro. Tente de novo em instantes.')
}
