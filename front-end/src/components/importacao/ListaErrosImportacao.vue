<script setup>
import { ref } from 'vue'

const props = defineProps({
  // Lista com_erro do preview: { linha, matricula, nome, motivo_erro }
  erros: { type: Array, default: () => [] },
  // Nome do arquivo baixado, ex.: "erros-importacao-2026.1.csv"
  nomeDownload: { type: String, default: 'erros-importacao.csv' },
})

const aviso = ref(null) // { texto, tipo: 'sucesso' | 'erro' }
let temporizadorAviso = null

const CABECALHO = ['Linha', 'Matrícula', 'Nome', 'Motivo do erro']

function colunas(registro) {
  return [registro.linha, registro.matricula ?? '', registro.nome ?? '', registro.motivo_erro]
}

function mostrarAviso(texto, tipo) {
  aviso.value = { texto, tipo }
  clearTimeout(temporizadorAviso)
  temporizadorAviso = setTimeout(() => {
    aviso.value = null
  }, 2500)
}

// Copia com as colunas separadas por tabulação: colando no Excel, cada uma cai na sua coluna.
async function copiarLista() {
  const linhas = [CABECALHO, ...props.erros.map(colunas)]
  const texto = linhas.map((linha) => linha.join('\t')).join('\n')
  try {
    await navigator.clipboard.writeText(texto)
    mostrarAviso('Lista copiada! Cole no Excel ou num documento.', 'sucesso')
  } catch {
    mostrarAviso('Não foi possível copiar. Use o "Baixar CSV".', 'erro')
  }
}

// Coloca aspas quando o valor tem ; aspas ou quebra de linha (senão a coluna se desmancha).
function celulaCsv(valor) {
  const texto = String(valor ?? '')
  return /[";\r\n]/.test(texto) ? `"${texto.replace(/"/g, '""')}"` : texto
}

// Monta o CSV no próprio navegador e baixa, sem passar pelo back.
// - Separador ";" (o Excel em português espera ponto e vírgula).
// - "\uFEFF" no começo (BOM): avisa ao Excel que o arquivo é UTF-8, para os acentos não quebrarem.
function baixarCsv() {
  const linhas = [CABECALHO, ...props.erros.map(colunas)]
  const conteudo = '\uFEFF' + linhas.map((linha) => linha.map(celulaCsv).join(';')).join('\r\n')

  const arquivo = new Blob([conteudo], { type: 'text/csv;charset=utf-8' })
  const endereco = URL.createObjectURL(arquivo)
  const link = document.createElement('a')
  link.href = endereco
  link.download = props.nomeDownload
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(endereco)

  mostrarAviso(`Arquivo "${props.nomeDownload}" baixado.`, 'sucesso')
}
</script>

<template>
  <div class="flex flex-col gap-3">
    <p v-if="erros.length === 0" class="px-6 py-4 text-sm italic text-gray-500">
      Nenhum registro com erro. 🎉
    </p>

    <template v-else>
      <div class="flex flex-wrap items-center gap-2 px-6 pt-4">
        <button
          type="button"
          class="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-blue-700 border border-blue-200 rounded-md hover:bg-blue-50"
          @click="copiarLista"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            class="h-4 w-4"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            aria-hidden="true"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"
            />
          </svg>
          Copiar lista
        </button>
        <button
          type="button"
          class="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-blue-700 border border-blue-200 rounded-md hover:bg-blue-50"
          @click="baixarCsv"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            class="h-4 w-4"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            aria-hidden="true"
          >
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"
            />
          </svg>
          Baixar CSV de erros
        </button>
        <span
          v-if="aviso"
          class="text-xs font-medium"
          :class="aviso.tipo === 'sucesso' ? 'text-emerald-700' : 'text-rose-700'"
          role="status"
        >
          {{ aviso.texto }}
        </span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="bg-gray-50 text-left text-gray-700 whitespace-nowrap">
            <tr>
              <th class="px-6 py-3 font-semibold">Linha</th>
              <th class="px-4 py-3 font-semibold">Matrícula</th>
              <th class="px-4 py-3 font-semibold">Nome</th>
              <th class="px-6 py-3 font-semibold">Motivo do erro</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="registro in erros"
              :key="`${registro.linha}-${registro.matricula}`"
              class="border-t border-gray-200 align-middle"
            >
              <td class="px-6 py-3 text-gray-500">{{ registro.linha }}</td>
              <td class="px-4 py-3 text-gray-700 whitespace-nowrap">
                {{ registro.matricula || '—' }}
              </td>
              <td class="px-4 py-3 text-gray-900 min-w-[200px]">{{ registro.nome || '—' }}</td>
              <td class="px-6 py-3 text-rose-700">{{ registro.motivo_erro }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </div>
</template>
