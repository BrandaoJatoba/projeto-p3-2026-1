import { useAuthStore } from '../stores/auth'

export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

let renovando = null // evita várias renovações simultâneas

async function renovarToken() {
  const refresh = localStorage.getItem('refresh_token')
  if (!refresh) throw new Error('sem refresh token')

  const r = await fetch(`${API_URL}/auth/refresh`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refresh }),
  })
  if (!r.ok) throw new Error('refresh recusado')

  const { access_token } = await r.json()
  useAuthStore().atualizarToken(access_token)
  return access_token
}

export async function apiFetch(caminho, opcoes = {}) {
  const auth = useAuthStore()
  const url = caminho.startsWith('http') ? caminho : `${API_URL}${caminho}`   // ← novo
  const enviar = (token) =>
    fetch(url, {                                                              // ← era `${API_URL}${caminho}`
      ...opcoes,
      headers: { ...(opcoes.headers ?? {}), ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    })

  const resposta = await enviar(auth.token)
  if (resposta.status !== 401) return resposta

  try {
    renovando ??= renovarToken().finally(() => { renovando = null })
    return await enviar(await renovando) // repete com o token novo
  } catch {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('usuario')
    auth.clear()
    const { default: router } = await import('../router') // import tardio evita ciclo
    router.push('/login')
    return resposta
  }
}