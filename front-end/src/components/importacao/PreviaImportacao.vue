<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  // Resposta do POST /importacao/discentes-basico/preview.
  resultado: { type: Object, required: true },
  // Semestre escolhido no formulário (o mesmo para todos os novos).
  semestre: { type: Object, default: null },
  nomeArquivo: { type: String, default: '' },
  confirmando: { type: Boolean, default: false },
})

const emit = defineEmits(['novo-envio', 'confirmar'])

// Valores de StatusEstudanteEnum (back-end/db/enumStatus.py) → texto e cor na tela.
const STATUS = {
  ATIVO: { rotulo: 'Ativo', classe: 'bg-emerald-100 text-emerald-800' },
  TRANCADO: { rotulo: 'Trancado', classe: 'bg-amber-100 text-amber-800' },
  'PROCESSO DE DESLIGAMENTO': {
    rotulo: 'Processo de desligamento',
    classe: 'bg-orange-100 text-orange-800',
  },
  DESLIGADO: { rotulo: 'Desligado', classe: 'bg-gray-200 text-gray-700' },
  'PÓS DEFESA': { rotulo: 'Pós-defesa', classe: 'bg-blue-100 text-blue-800' },
  TITULADO: { rotulo: 'Titulado', classe: 'bg-violet-100 text-violet-800' },
}

function status(valor) {
  return STATUS[valor] || { rotulo: valor || '—', classe: 'bg-gray-100 text-gray-700' }
}

const novos = computed(() => props.resultado?.novos || [])
const jaCadastrados = computed(() => props.resultado?.ja_cadastrados || [])
const comErro = computed(() => props.resultado?.com_erro || [])

// Os totais vêm prontos do back; se faltarem, conta as listas.
const totais = computed(() => ({
  novos: props.resultado?.total_novos ?? novos.value.length,
  jaCadastrados: props.resultado?.total_ja_cadastrados ?? jaCadastrados.value.length,
  comErro: props.resultado?.total_com_erro ?? comErro.value.length,
  linhas: props.resultado?.total_linhas_lidas,
}))

const abas = computed(() => [
  { chave: 'novos', rotulo: 'Novos discentes', quantidade: novos.value.length },
  { chave: 'ja', rotulo: 'Já cadastrados', quantidade: jaCadastrados.value.length },
  { chave: 'erros', rotulo: 'Com erro', quantidade: comErro.value.length },
])

const abaAtiva = ref('novos')

function nomeDoSeparador(delimitador) {
  if (delimitador === '\t') return 'tabulação'
  return delimitador ? `"${delimitador}"` : '—'
}

function plural(quantidade, singular, pluralTexto) {
  return `${quantidade} ${quantidade === 1 ? singular : pluralTexto}`
}
</script>

<template>
  <section class="flex flex-col gap-6">
    <!-- Cards com os totais -->
    <div class="grid grid-cols-1 sm:grid-cols-3 gap-6">
      <div class="p-5 rounded-xl border border-emerald-200 bg-emerald-50 shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider mb-1 text-emerald-800">
          Novos discentes
        </p>
        <p class="text-3xl font-extrabold text-emerald-700">{{ totais.novos }}</p>
        <p class="text-xs text-emerald-800 mt-1">Serão cadastrados ao confirmar</p>
      </div>
      <div class="p-5 rounded-xl border border-gray-200 bg-white shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider mb-1 text-gray-500">
          Já cadastrados
        </p>
        <p class="text-3xl font-extrabold text-gray-900">{{ totais.jaCadastrados }}</p>
        <p class="text-xs text-gray-500 mt-1">Serão ignorados (nada muda)</p>
      </div>
      <div
        class="p-5 rounded-xl border shadow-sm"
        :class="totais.comErro ? 'border-rose-200 bg-rose-50' : 'border-gray-200 bg-white'"
      >
        <p
          class="text-xs font-semibold uppercase tracking-wider mb-1"
          :class="totais.comErro ? 'text-rose-700' : 'text-gray-500'"
        >
          Com erro
        </p>
        <p
          class="text-3xl font-extrabold"
          :class="totais.comErro ? 'text-rose-600' : 'text-gray-900'"
        >
          {{ totais.comErro }}
        </p>
        <p class="text-xs mt-1" :class="totais.comErro ? 'text-rose-700' : 'text-gray-500'">
          Não serão cadastrados
        </p>
      </div>
    </div>

    <p class="text-xs text-gray-500">
      <span v-if="nomeArquivo"
        >Arquivo: <strong>{{ nomeArquivo }}</strong> ·
      </span>
      <span v-if="semestre"
        >Período de ingresso: <strong>{{ semestre.codigo_semestre }}</strong> ·
      </span>
      <span v-if="totais.linhas != null">{{ totais.linhas }} linhas lidas · </span>
      Codificação {{ resultado.codificacao_detectada || '—' }} · separador
      {{ nomeDoSeparador(resultado.delimitador_detectado) }}
    </p>

    <div class="bg-white rounded-2xl border border-gray-200 shadow-sm">
      <!-- Abas -->
      <div class="flex flex-wrap gap-1 px-4 pt-4 border-b border-gray-200" role="tablist">
        <button
          v-for="aba in abas"
          :key="aba.chave"
          type="button"
          role="tab"
          :aria-selected="abaAtiva === aba.chave"
          class="px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors"
          :class="
            abaAtiva === aba.chave
              ? 'border-blue-600 text-blue-800'
              : 'border-transparent text-gray-500 hover:text-gray-800'
          "
          @click="abaAtiva = aba.chave"
        >
          {{ aba.rotulo }}
          <span class="ml-1 text-xs text-gray-400">({{ aba.quantidade }})</span>
        </button>
      </div>

      <!-- ===== Aba 1: Novos ===== -->
      <template v-if="abaAtiva === 'novos'">
        <p v-if="novos.length === 0" class="p-6 text-sm italic text-gray-500">
          Nenhum aluno novo neste arquivo.
        </p>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead class="bg-gray-50 text-left text-gray-700 whitespace-nowrap">
              <tr>
                <th class="px-6 py-3 font-semibold">Linha</th>
                <th class="px-4 py-3 font-semibold">Matrícula</th>
                <th class="px-4 py-3 font-semibold">Nome</th>
                <th class="px-4 py-3 font-semibold">Status</th>
                <th class="px-6 py-3 font-semibold">Semestre de ingresso</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="aluno in novos"
                :key="`${aluno.linha}-${aluno.matricula}`"
                class="border-t border-gray-200 align-middle"
              >
                <td class="px-6 py-3 text-gray-500">{{ aluno.linha }}</td>
                <td class="px-4 py-3 text-gray-700 whitespace-nowrap">{{ aluno.matricula }}</td>
                <td class="px-4 py-3 font-medium text-gray-900">{{ aluno.nome }}</td>
                <td class="px-4 py-3">
                  <span
                    class="inline-block px-2.5 py-1 rounded-full text-xs font-semibold whitespace-nowrap"
                    :class="status(aluno.status_atual).classe"
                  >
                    {{ status(aluno.status_atual).rotulo }}
                  </span>
                </td>
                <td class="px-6 py-3 text-gray-700">{{ semestre?.codigo_semestre || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>

      <!-- ===== Aba 2: Já cadastrados ===== -->
      <template v-else-if="abaAtiva === 'ja'">
        <p class="px-6 pt-4 text-sm text-gray-600">
          Estes alunos já existem no sistema. <strong>Nada será alterado</strong> no cadastro deles.
        </p>
        <p v-if="jaCadastrados.length === 0" class="p-6 text-sm italic text-gray-500">
          Nenhum aluno do arquivo já estava cadastrado.
        </p>
        <div v-else class="overflow-x-auto mt-2">
          <table class="w-full text-sm">
            <thead class="bg-gray-50 text-left text-gray-700 whitespace-nowrap">
              <tr>
                <th class="px-6 py-3 font-semibold">Linha</th>
                <th class="px-4 py-3 font-semibold">Matrícula</th>
                <th class="px-4 py-3 font-semibold">Nome no CSV</th>
                <th class="px-6 py-3 font-semibold">Nome no sistema</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="aluno in jaCadastrados"
                :key="`${aluno.linha}-${aluno.matricula}`"
                class="border-t border-gray-200 align-middle"
              >
                <td class="px-6 py-3 text-gray-500">{{ aluno.linha }}</td>
                <td class="px-4 py-3 text-gray-700 whitespace-nowrap">{{ aluno.matricula }}</td>
                <td class="px-4 py-3 text-gray-900">{{ aluno.nome_csv }}</td>
                <td class="px-6 py-3 text-gray-900">
                  {{ aluno.nome_sistema }}
                  <p
                    v-if="aluno.nome_csv !== aluno.nome_sistema"
                    class="mt-0.5 text-xs text-amber-700"
                  >
                    Nome diferente do CSV (o do sistema continua valendo)
                  </p>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>

      <!-- ===== Aba 3: Com erro ===== -->
      <template v-else>
        <p class="px-6 pt-4 text-sm text-gray-600">
          Estes registros <strong>não serão cadastrados</strong>. Use esta lista para fazer o
          cadastro manual depois.
        </p>
        <p v-if="comErro.length === 0" class="p-6 text-sm italic text-gray-500">
          Nenhum registro com erro. 🎉
        </p>
        <div v-else class="overflow-x-auto mt-2">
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
                v-for="registro in comErro"
                :key="`${registro.linha}-${registro.matricula}`"
                class="border-t border-gray-200 align-middle"
              >
                <td class="px-6 py-3 text-gray-500">{{ registro.linha }}</td>
                <td class="px-4 py-3 text-gray-700 whitespace-nowrap">
                  {{ registro.matricula || '—' }}
                </td>
                <td class="px-4 py-3 text-gray-900">{{ registro.nome || '—' }}</td>
                <td class="px-6 py-3 text-rose-700">{{ registro.motivo_erro }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </div>

    <!-- Botões -->
    <div class="flex flex-wrap items-center gap-4">
      <button
        type="button"
        class="px-4 py-2.5 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
        :disabled="confirmando"
        @click="emit('novo-envio')"
      >
        Cancelar / Novo envio
      </button>
      <button
        type="button"
        class="px-5 py-2.5 text-sm font-semibold text-white bg-blue-600 rounded-md hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
        :disabled="novos.length === 0 || confirmando"
        @click="emit('confirmar')"
      >
        {{
          confirmando
            ? 'Cadastrando...'
            : `Confirmar Cadastro (${plural(novos.length, 'aluno', 'alunos')})`
        }}
      </button>
      <p v-if="novos.length === 0" class="text-sm text-gray-500">
        Nenhum aluno novo para cadastrar.
      </p>
    </div>
  </section>
</template>
