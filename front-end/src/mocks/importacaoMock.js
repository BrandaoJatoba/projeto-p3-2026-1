// TEMPORÁRIO: dados de exemplo no formato exato do back, para montar a tela enquanto as rotas
// de importação (PAP-36) não estão na dev. Apagar este arquivo (e a pasta mocks) quando chegarem.

// Formato de schemas.py → ImportacaoDiscentePreviewResponse
export const previaImportacaoMock = {
  codificacao_detectada: 'latin-1',
  delimitador_detectado: ';',
  total_linhas_lidas: 9,
  total_novos: 4,
  total_ja_cadastrados: 2,
  total_com_erro: 3,
  novos: [
    { linha: 2, matricula: '20261001', nome: 'Ana Beatriz Souza', status_atual: 'ATIVO' },
    { linha: 3, matricula: '20261002', nome: 'Carlos Eduardo Lima', status_atual: 'ATIVO' },
    { linha: 5, matricula: '20261004', nome: 'Fernanda Rocha Melo', status_atual: 'TRANCADO' },
    { linha: 8, matricula: '20261007', nome: 'João Pedro Albuquerque', status_atual: 'ATIVO' },
  ],
  ja_cadastrados: [
    {
      linha: 4,
      matricula: '20242002',
      nome_csv: 'Bruno Carvalho Lima',
      nome_sistema: 'Bruno Carvalho Lima',
      status_csv: 'ATIVO',
    },
    {
      linha: 6,
      matricula: '20251004',
      nome_csv: 'Diego F. Alves',
      nome_sistema: 'Diego Ferreira Alves',
      status_csv: 'ATIVO',
    },
  ],
  com_erro: [
    {
      linha: 7,
      matricula: '20261006',
      nome: 'Larissa Moura',
      motivo_erro: 'Status "EM ANÁLISE" não reconhecido.',
    },
    { linha: 9, matricula: null, nome: 'Rafael Teixeira', motivo_erro: 'Matrícula vazia.' },
    {
      linha: 10,
      matricula: '20261002',
      nome: 'Carlos Eduardo Lima',
      motivo_erro: 'Matrícula repetida no arquivo (já aparece na linha 3).',
    },
  ],
}

// Formato de schemas.py → ImportacaoConfirmarResponse.
// "Cadastra" todos menos o último, que vira um erro de exemplo (para dar para ver tudo na tela).
export function criarConfirmacaoMock(itens) {
  const ultimo = itens[itens.length - 1]
  return {
    inseridos: Math.max(itens.length - 1, 0),
    ignorados_ja_existentes: 0,
    erros_execucao: ultimo
      ? [
          {
            matricula: ultimo.matricula,
            motivo_erro: 'Falha ao cadastrar: erro de exemplo (dados fictícios).',
          },
        ]
      : [],
  }
}
