<script setup>
import { computed } from 'vue'
import ListaErrosImportacao from './ListaErrosImportacao.vue'

const props = defineProps({
  // Resposta do POST /importacao/discentes-basico/confirmar.
  conclusao: { type: Object, required: true },
  semestre: { type: Object, default: null },
  // Lista com_erro da pré-visualização (linhas do arquivo que não foram cadastradas).
  errosDoArquivo: { type: Array, default: () => [] },
})

const emit = defineEmits(['nova-importacao'])

const inseridos = computed(() => props.conclusao?.inseridos ?? 0)
const ignorados = computed(() => props.conclusao?.ignorados_ja_existentes ?? 0)
const errosGravacao = computed(() => props.conclusao?.erros_execucao || [])

const nomeDownloadErros = computed(
  () => `erros-importacao-${props.semestre?.codigo_semestre || 'semestre'}.csv`,
)

function plural(quantidade, singular, pluralTexto) {
  return `${quantidade} ${quantidade === 1 ? singular : pluralTexto}`
}
</script>

<template>
  <section class="flex flex-col gap-6">
    <!-- Resumo -->
    <div class="px-6 py-5 rounded-2xl border border-emerald-200 bg-emerald-50">
      <p class="text-lg font-bold text-emerald-900">Importação concluída</p>
      <p class="mt-1 text-sm text-emerald-900">
        {{ plural(inseridos, 'aluno cadastrado', 'alunos cadastrados') }}
        <template v-if="semestre"> no período {{ semestre.codigo_semestre }}</template
        >. Cada um já tem dissertação, qualificação e defesa criadas, com os prazos calculados.
      </p>
    </div>

    <div class="grid grid-cols-1 sm:grid-cols-3 gap-6">
      <div class="p-5 rounded-xl border border-emerald-200 bg-white shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider mb-1 text-emerald-800">
          Cadastrados
        </p>
        <p class="text-3xl font-extrabold text-emerald-700">{{ inseridos }}</p>
      </div>
      <div class="p-5 rounded-xl border border-gray-200 bg-white shadow-sm">
        <p class="text-xs font-semibold uppercase tracking-wider mb-1 text-gray-500">Já existiam</p>
        <p class="text-3xl font-extrabold text-gray-900">{{ ignorados }}</p>
        <p class="text-xs text-gray-500 mt-1">Cadastrados por outra pessoa depois da análise</p>
      </div>
      <div
        class="p-5 rounded-xl border shadow-sm"
        :class="errosGravacao.length ? 'border-rose-200 bg-rose-50' : 'border-gray-200 bg-white'"
      >
        <p
          class="text-xs font-semibold uppercase tracking-wider mb-1"
          :class="errosGravacao.length ? 'text-rose-700' : 'text-gray-500'"
        >
          Erros na gravação
        </p>
        <p
          class="text-3xl font-extrabold"
          :class="errosGravacao.length ? 'text-rose-600' : 'text-gray-900'"
        >
          {{ errosGravacao.length }}
        </p>
      </div>
    </div>

    <div class="flex flex-wrap items-center gap-4">
      <router-link
        to="/estudantes"
        class="px-5 py-2.5 text-sm font-semibold text-white bg-blue-600 rounded-md hover:bg-blue-500"
      >
        Ver lista de estudantes
      </router-link>
      <button
        type="button"
        class="px-4 py-2.5 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
        @click="emit('nova-importacao')"
      >
        Nova importação
      </button>
    </div>

    <!-- Erros na hora de gravar (devolvidos pelo confirmar) -->
    <div v-if="errosGravacao.length" class="bg-white rounded-2xl border border-rose-200 shadow-sm">
      <div class="px-6 pt-5">
        <p class="text-sm font-semibold text-gray-900">Erros na gravação</p>
        <p class="mt-1 text-xs text-gray-500">
          Se o motivo começar com "Cadastrado, mas...", o aluno foi cadastrado e só o cálculo dos
          prazos falhou. Nos outros casos, ele não foi cadastrado.
        </p>
      </div>
      <div class="overflow-x-auto mt-3">
        <table class="w-full text-sm">
          <thead class="bg-gray-50 text-left text-gray-700 whitespace-nowrap">
            <tr>
              <th class="px-6 py-3 font-semibold">Matrícula</th>
              <th class="px-6 py-3 font-semibold">Motivo</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="erro in errosGravacao"
              :key="`${erro.matricula}-${erro.motivo_erro}`"
              class="border-t border-gray-200"
            >
              <td class="px-6 py-3 text-gray-700 whitespace-nowrap">{{ erro.matricula }}</td>
              <td class="px-6 py-3 text-rose-700">{{ erro.motivo_erro }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Lista isolada de erros do arquivo: continua visível e exportável depois de confirmar -->
    <div class="bg-white rounded-2xl border border-gray-200 shadow-sm">
      <div class="px-6 pt-5">
        <p class="text-sm font-semibold text-gray-900">
          Registros do arquivo que não foram cadastrados ({{ errosDoArquivo.length }})
        </p>
        <p class="mt-1 text-xs text-gray-500">
          Linhas com erro na análise. Copie ou baixe a lista para fazer o cadastro manual.
        </p>
      </div>
      <ListaErrosImportacao :erros="errosDoArquivo" :nome-download="nomeDownloadErros" />
    </div>
  </section>
</template>
