"""
Cria as tabelas e os dados iniciais (perfis, usuários, tipos de prazo, gatilhos e disciplinas).

Uso (dentro de back-end/):
    python -m scripts.init_database                      -> uso normal
    python -m scripts.init_database --forcar-templates   -> restaura o texto padrão de todos os gatilhos
"""
import os
import sys

from app.core.database import Base, SessionLocal, engine

# Importar TODOS os módulos de models registra as tabelas em Base.metadata.
# Sem isso, create_all não cria as tabelas (e as FKs por string não resolvem).
from app.alerts import models as alerts_models
from app.auth import models as auth_models
from app.calendar import models as calendar_models  # noqa: F401
from app.curriculum import models as curriculum_models
from app.milestones import models as milestones_models  # noqa: F401
from app.people import models as people_models  # noqa: F401

from app.auth.repositories import user as user_repo

PERFIS_PADRAO = [
    {"nome_perfil": "ADMIN", "descricao": "Administrador com acesso total ao sistema"},
    {"nome_perfil": "SECRETARIA", "descricao": "Acesso operacional às rotas da Secretaria"},
    {"nome_perfil": "COORDENACAO", "descricao": "Acesso às rotas da Coordenação"},
    {"nome_perfil": "DISCENTE", "descricao": "Acesso limitado do Estudante"},
]

# ==========================================================================
# TIPOS DE PRAZO E GATILHOS PADRÃO
# ==========================================================================
# IMPORTANTE: os textos NÃO podem ter números escritos à mão ("faltam 30 dias").
# O gatilho dispara sempre que dias_restantes <= dias_antecedencia (inclusive
# alertas atrasados), então o número real quase nunca coincide com o do gatilho.
# Use as variáveis do minuta_service; elas são preenchidas com o valor real:
#   {situacao_prazo} -> "vence em 13 dias", "vence hoje", "venceu há 3 dias"
#   {data_limite}    -> DD/MM/AAAA          {nome_prazo} -> nome do tipo de prazo
# (veja a lista completa no topo de app/alerts/services/minuta_service.py)
PRAZOS_E_GATILHOS_PADRAO = [
    {
        "codigo_prazo": "QUALIFICACAO",
        "nome_prazo": "Exame de Qualificação",
        "descricao": "Defesa de proposta até o 3º semestre letivo",
        "gatilhos": [
            {"dias": 90, "msg": "Lembrete: o prazo limite para o seu Exame de Qualificação {situacao_prazo} (data limite: {data_limite}). Converse com seu(sua) orientador(a) para planejar a banca com antecedência."},
            {"dias": 30, "msg": "Atenção: o prazo limite para o seu Exame de Qualificação {situacao_prazo} (data limite: {data_limite}). Caso a banca ainda não esteja agendada, procure seu(sua) orientador(a) e a Secretaria com urgência."},
            {"dias": 0,  "msg": "Alerta: o prazo limite para o seu Exame de Qualificação {situacao_prazo} (data limite: {data_limite}). Se a banca ainda não foi realizada, entre em contato com a Secretaria imediatamente para regularizar a sua situação."},
        ],
    },
    {
        "codigo_prazo": "HOMOLOGACAO_BANCA",
        "nome_prazo": "Solicitação de Banca Examinadora",
        "descricao": "Envio do requerimento de banca à secretaria (mínimo 30 dias antes da defesa)",
        "gatilhos": [
            {"dias": 45, "msg": "Lembrete: a data limite para a sua defesa é {data_limite} ({situacao_prazo}). Providencie com seu(sua) orientador(a) o requerimento de homologação da banca examinadora junto à Secretaria, respeitando os prazos do Regimento."},
            {"dias": 35, "msg": "Atenção: a data limite para a sua defesa é {data_limite} ({situacao_prazo}) e a solicitação da banca examinadora consta como pendente. Envie o requerimento à Secretaria o quanto antes."},
        ],
    },
    {
        "codigo_prazo": "DEFESA",
        "nome_prazo": "Defesa de Dissertação",
        "descricao": "Prazo máximo de conclusão do mestrado (24 meses)",
        "gatilhos": [
            {"dias": 180, "msg": "Aviso: o prazo limite para a defesa da sua dissertação {situacao_prazo} (data limite: {data_limite}). Comece a organizar a banca e a versão final do texto com seu(sua) orientador(a)."},
            {"dias": 90,  "msg": "Atenção: o prazo limite para a defesa da sua dissertação {situacao_prazo} (data limite: {data_limite}). Confirme com seu(sua) orientador(a) a data da defesa e a composição da banca."},
            {"dias": 30,  "msg": "Urgente: o prazo limite para a defesa da sua dissertação {situacao_prazo} (data limite: {data_limite}). Procure a Secretaria imediatamente caso a defesa ainda não esteja agendada."},
        ],
    },
    {
        "codigo_prazo": "VERSAO_FINAL_DEFESA",
        "nome_prazo": "Entrega de Correções Pós-Defesa",
        "descricao": "Prazo de correções exigidas pela banca (30 ou 60 dias)",
        "gatilhos": [
            {"dias": 15, "msg": "Lembrete: o prazo para o envio das correções da sua dissertação {situacao_prazo} (data limite: {data_limite})."},
            {"dias": 5,  "msg": "Urgente: o prazo para o envio da versão corrigida da sua dissertação {situacao_prazo} (data limite: {data_limite}). O não cumprimento do prazo implica reprovação, conforme o Regimento."},
        ],
    },
    {
        "codigo_prazo": "DIPLOMA_POS_DEFESA",
        "nome_prazo": "Abertura de Processo de Diploma",
        "descricao": "Prazo de 60 dias corridos pós-defesa para inclusão de documentação no SIGAA",
        "gatilhos": [
            {"dias": 30, "msg": "Aviso: o prazo para o envio dos documentos de expedição do seu diploma {situacao_prazo} (data limite: {data_limite})."},
            {"dias": 10, "msg": "Urgente: o prazo para o envio dos documentos de expedição do seu diploma {situacao_prazo} (data limite: {data_limite})."},
        ],
    },
]

# Textos antigos (com número fixo). Servem apenas para reconhecer gatilhos que
# NUNCA foram editados pela Secretaria e podem ser atualizados com segurança.
TEMPLATES_LEGADOS = {
    'Atenção: Seu prazo limite para qualificação vence em 90 dias.',
    'Urgente: Faltam 30 dias para o prazo limite da sua qualificação.',
    'Alerta: Hoje é o prazo limite para a realização da sua qualificação.',
    'Lembrete: A solicitação de banca de defesa deve ser submetida em breve (mínimo 30 dias antes da defesa).',
    'Atenção: Faltam apenas 5 dias para o prazo limite de solicitação da banca examinadora.',
    'Aviso: Faltam 6 meses para o prazo limite de defesa da sua dissertação.',
    'Atenção: Faltam 3 meses para a data limite da sua defesa de dissertação.',
    'Urgente: Faltam 30 dias para o prazo final de defesa.',
    'Lembrete: Faltam 15 dias para o envio das correções da sua dissertação.',
    'Urgente: Faltam 5 dias para o término do prazo de envio da versão corrigida.',
    'Aviso: Faltam 30 dias para encerrar o prazo limite de envio dos documentos para expedição do diploma.',
    'Urgente: Faltam 10 dias para o prazo limite do processo de diploma.',
}


DISCIPLINAS_PADRAO = [
    # ================= GRUPO 1 =================
    {"codigo": "PPGI 001", "nome": "Teoria da Computação", "grupo": "GRUPO 1", "natureza": "BASICAS", "creditos": 4, "obrigatoria": True},
    {"codigo": "PPGI 002", "nome": "Projeto e Análise de Algoritmos", "grupo": "GRUPO 1", "natureza": "BASICAS", "creditos": 4, "obrigatoria": True},
    {"codigo": "PPGI 026", "nome": "Otimização Contínua e Combinatória", "grupo": "GRUPO 1", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 031", "nome": "Teoria dos Grafos", "grupo": "GRUPO 1", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},

    # ================= GRUPO 2 =================
    {"codigo": "PPGI 003", "nome": "Engenharia de Software", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 007", "nome": "Especificação e Verificação Formal de Sistemas", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 008", "nome": "Inteligência Artificial", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 009", "nome": "Computação Gráfica", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 010", "nome": "Processamento de Imagem", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 011", "nome": "Aprendizagem de Máquina", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 016-07", "nome": "Tópicos Especiais em Computação Visual e Inteligente – Visão Computacional", "grupo": "GRUPO 2", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 016-10", "nome": "Tópicos Especiais em Engenharia de Sistemas Computacionais – Testes de Software", "grupo": "GRUPO 2", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 016-12", "nome": "Tópicos Especiais em Engenharia de Sistemas Computacionais - Técnicas de otimização bioinspiradas", "grupo": "GRUPO 2", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 017-08", "nome": "Tópicos Especiais em Computação Visual e Inteligente: Exploração e Mineração de Dados", "grupo": "GRUPO 2", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 017-10", "nome": "Tópicos Especiais em Computação Visual e Inteligente: Aprendizagem Profunda", "grupo": "GRUPO 2", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 028", "nome": "Inteligência Artificial aplicada à Engenharia de Software", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 029", "nome": "Ciência de Dados", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 034", "nome": "Processamento de Linguagem Natural", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 035", "nome": "Qualidade de Software em Metodologias Ágeis", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 038", "nome": "Boas Práticas em Aprendizagem de Máquina", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 039", "nome": "Sistemas Suportados por Aprendizagem de Máquina", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 040", "nome": "Redes Neurais e Aprendizado Profundo", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 041", "nome": "Verificação e Validação de Sistemas suportados por Aprendizagem de Máquina", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 043", "nome": "Estatística Aplicada à Pesquisa em Computação", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 046", "nome": "Informática na Educação", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 048", "nome": "Fundamentos de Inteligência Artificial aplicados à Medicina", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 050", "nome": "Redes de Petri", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 051", "nome": "Engenharia de Software Experimental", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 052", "nome": "Visão Computacional", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 058", "nome": "Inteligência Artificial Generativa", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 063", "nome": "Agentes Inteligentes", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 065", "nome": "Sistemas de Controle Inteligente", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 066", "nome": "Inteligência Artificial na Educação", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 067", "nome": "Engenharia de Software Baseada em Evidências", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 069", "nome": "Meta-Aprendizagem", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 070", "nome": "Aprendizado de Máquina para Ambientes Não Estacionários", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 071", "nome": "Aprendizado por Reforço", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 072", "nome": "Fundamentos de Sistemas de Tempo Real", "grupo": "GRUPO 2", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},

    # ================= GRUPO 3 =================
    {"codigo": "PPGI 027", "nome": "Modelagem Computacional de Sistemas Biológicos", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 030", "nome": "Projeto e Implementação de Redes de Sensores", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 032", "nome": "Gamificação na Educação", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 033", "nome": "Projeto de Simulação e Experimentos em Redes de Sensores sem fio", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 036", "nome": "Engenharia de Feixes Acústicos", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 037", "nome": "Tecnologias Digitais Emergentes", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 042", "nome": "Gamificação Experimental", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 049", "nome": "Projeto de Banco de Dados: Fundamentos, Modelos e Tecnologias", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 054", "nome": "Gerência e Processamento de Dados em Larga Escala", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 060", "nome": "System of Systems Design and Architecture", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 064", "nome": "Aprendizagem de Máquina para dispositivos de Borda", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 068", "nome": "Introdução à Identificação de Sistemas Dinâmicos", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 073", "nome": "Acessibilidade Digital: Fundamentos, Métodos e Tecnologias", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 074", "nome": "Simulação em Tempo Real e Hardware-in-the-Loop", "grupo": "GRUPO 3", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},

    # ================= GRUPO 4 =================
    {"codigo": "PPGI 016-04", "nome": "Tópicos: Computação Aplicada à Educação", "grupo": "GRUPO 4", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 016-11", "nome": "Tópicos Especiais Em Engenharia De Sistemas Computacionais: Navegação De Robôs", "grupo": "GRUPO 4", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 017-06", "nome": "Tópicos Especiais em Computação Visual e Inteligente: Bancos de Dados Não-relacionais (NoSQL)", "grupo": "GRUPO 4", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 017-11", "nome": "Metodologia Científica", "grupo": "GRUPO 4", "natureza": "TOPICOS_ESPECIAIS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 053", "nome": "Metodologia Científica", "grupo": "GRUPO 4", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 056", "nome": "Introdução a Identificação de Sistemas", "grupo": "GRUPO 4", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},
    {"codigo": "PPGI 057", "nome": "Revisão Sistemática da Literatura", "grupo": "GRUPO 4", "natureza": "ELETIVAS", "creditos": 4, "obrigatoria": False},

    # ================= GRUPO 5 =================
    # Disciplinas da graduação em Ciência da Computação (PPC 2019, ajustes NDE 2025).
    # Inclui apenas as obrigatórias da formação geral (24) e as disciplinas das ênfases (16).
    # Natureza DOCENCIA: usadas no Estágio Docência (não pertencem ao Mestrado).
    # Créditos = carga horária / 18 (72h = 4, 144h = 8, 288h = 16).

    # --- Obrigatórias da formação geral ---
    {"codigo": "COMP359", "nome": "Programação 1", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP360", "nome": "Lógica para Computação", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP361", "nome": "Computação, Sociedade e Ética", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP362", "nome": "Matemática Discreta", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP363", "nome": "Cálculo Diferencial e Integral", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 8, "obrigatoria": False},
    {"codigo": "COMP364", "nome": "Estrutura de Dados", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP365", "nome": "Banco de Dados", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP366", "nome": "Organização e Arquitetura de Computadores", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP367", "nome": "Geometria Analítica", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP368", "nome": "Redes de Computadores", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP369", "nome": "Teoria dos Grafos", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP370", "nome": "Probabilidade e Estatística", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP371", "nome": "Álgebra Linear", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP372", "nome": "Programação 2", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP373", "nome": "Programação 3", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP374", "nome": "Projeto e Análise de Algoritmos", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP376", "nome": "Teoria da Computação", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP378", "nome": "Sistemas Operacionais", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP379", "nome": "Compiladores", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP380", "nome": "Inteligência Artificial", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP381", "nome": "Computação Gráfica", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP382", "nome": "Projeto e Desenvolvimento de Sistemas", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 16, "obrigatoria": False},
    {"codigo": "COMP386", "nome": "Metodologia de Pesquisa e Trabalho Individual", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},
    {"codigo": "COMP387", "nome": "Noções de Direito", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},

    # --- Disciplinas das ênfases ---
    {"codigo": "COMP404", "nome": "Cálculo 3", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Computação Visual, Sistemas Inteligentes e Sistemas de Computação
    {"codigo": "COMP389", "nome": "Conceitos de Linguagem de Programação", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Informação
    {"codigo": "COMP390", "nome": "Aprendizagem de Máquina", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Computação Visual e Sistemas Inteligentes
    {"codigo": "COMP391", "nome": "Sistemas Digitais", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Computação
    {"codigo": "COMP392", "nome": "Sistemas Distribuídos", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Informação
    {"codigo": "COMP393", "nome": "Redes Neurais e Aprendizado Profundo", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Computação Visual e Sistemas Inteligentes
    # ATENÇÃO: no PPC o FPGA aparece com o código COMP393, o mesmo de Redes Neurais e Aprendizado
    # Profundo (provável erro de digitação). Aqui foi usado COMP394 para manter os códigos únicos;
    # confirme o código oficial no SIGAA.
    {"codigo": "COMP394", "nome": "FPGA", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Computação
    {"codigo": "COMP395", "nome": "Interação Homem-Máquina", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Informação
    {"codigo": "COMP396", "nome": "Processamento Digital de Imagens", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Computação Visual
    {"codigo": "COMP397", "nome": "Computação Evolucionária", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas Inteligentes
    {"codigo": "COMP398", "nome": "Sistemas Embarcados", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Computação
    {"codigo": "COMP399", "nome": "Gerência de Projeto", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Informação
    {"codigo": "COMP400", "nome": "Visão Computacional", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Computação Visual
    {"codigo": "COMP401", "nome": "Ciência de Dados", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas Inteligentes
    {"codigo": "COMP402", "nome": "Microcontroladores e Aplicações", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Computação
    {"codigo": "COMP403", "nome": "Segurança de Sistemas Computacionais", "grupo": "GRUPO 5", "natureza": "DOCENCIA", "creditos": 4, "obrigatoria": False},  # Sistemas de Informação
]


def garantir_diretorio_banco():
    """Cria a pasta do arquivo SQLite, lida direto da URL do engine (sem caminho duplicado)."""
    caminho_banco = engine.url.database
    pasta_banco = os.path.dirname(caminho_banco) if caminho_banco else ""
    if pasta_banco and not os.path.exists(pasta_banco):
        os.makedirs(pasta_banco, exist_ok=True)
        print(f"Pasta '{pasta_banco}' criada com sucesso!")


def inicializar_perfis(db):
    print("Verificando perfis padrão...")
    for perfil_info in PERFIS_PADRAO:
        perfil = db.query(auth_models.Perfil).filter(
            auth_models.Perfil.nome_perfil == perfil_info["nome_perfil"]
        ).first()
        if not perfil:
            db.add(auth_models.Perfil(
                nome_perfil=perfil_info["nome_perfil"],
                descricao=perfil_info["descricao"],
            ))
    db.commit()


def inicializar_prazos_e_gatilhos(db, forcar_templates=False):
    """
    Cria os tipos de prazo e gatilhos padrão e mantém os textos em dia.

    - Tipo de prazo novo: cria o tipo e todos os seus gatilhos.
    - Tipo de prazo existente: NÃO recria gatilhos (a Secretaria pode ter
      excluído ou desativado alguns de propósito), mas atualiza o texto dos
      gatilhos que ainda estão com o template antigo (número fixo) ou vazio.
    - Textos personalizados pela Secretaria são preservados.
    - forcar_templates=True sobrescreve o texto de TODOS os gatilhos padrão
      (use só se quiser voltar ao texto original).
    """
    print("Verificando tipos de prazos e gatilhos de alertas padrão...")
    atualizados = 0
    preservados = 0

    for item in PRAZOS_E_GATILHOS_PADRAO:
        tipo = db.query(alerts_models.TipoPrazo).filter(
            alerts_models.TipoPrazo.codigo_prazo == item["codigo_prazo"]
        ).first()

        if tipo is None:
            tipo = alerts_models.TipoPrazo(
                codigo_prazo=item["codigo_prazo"],
                nome_prazo=item["nome_prazo"],
                descricao=item["descricao"],
            )
            db.add(tipo)
            db.commit()
            db.refresh(tipo)

            for g in item["gatilhos"]:
                db.add(alerts_models.GatilhoAlerta(
                    id_tipo_prazo=tipo.id_tipo_prazo,
                    dias_antecedencia=g["dias"],
                    mensagem_template=g["msg"],
                ))
            db.commit()
            continue

        # Tipo já existe: só sincroniza os textos
        for g in item["gatilhos"]:
            gatilho = db.query(alerts_models.GatilhoAlerta).filter(
                alerts_models.GatilhoAlerta.id_tipo_prazo == tipo.id_tipo_prazo,
                alerts_models.GatilhoAlerta.dias_antecedencia == g["dias"],
            ).first()
            if gatilho is None:
                continue  # foi removido de propósito; não recria

            atual = (gatilho.mensagem_template or "").strip()
            if forcar_templates or not atual or atual in TEMPLATES_LEGADOS:
                if gatilho.mensagem_template != g["msg"]:
                    gatilho.mensagem_template = g["msg"]
                    atualizados += 1
            elif atual != g["msg"]:
                preservados += 1

    db.commit()
    if atualizados:
        print(f"{atualizados} template(s) de gatilho atualizado(s) para o texto com variáveis.")
    if preservados:
        print(f"{preservados} template(s) personalizado(s) preservado(s).")


def inicializar_disciplinas(db):
    print("Verificando catálogo de disciplinas padrão...")
    novas_count = 0
    for d in DISCIPLINAS_PADRAO:
        existente = db.query(curriculum_models.Disciplina).filter(
            curriculum_models.Disciplina.codigo_disciplina == d["codigo"]
        ).first()

        if not existente:
            db.add(curriculum_models.Disciplina(
                codigo_disciplina=d["codigo"],
                nome_disciplina=d["nome"],
                grupo_disciplina=d["grupo"],
                natureza_disciplina=d["natureza"],
                creditos=d["creditos"],
                eh_obrigatoria=d["obrigatoria"],
            ))
            novas_count += 1

    if novas_count > 0:
        db.commit()
        print(f"{novas_count} disciplinas inseridas no banco com sucesso!")
    else:
        print("Todas as disciplinas padrão já estão cadastradas.")


def vincular_perfil_usuario(db, id_usuario, nome_perfil):
    perfil = db.query(auth_models.Perfil).filter(
        auth_models.Perfil.nome_perfil == nome_perfil
    ).first()
    if not perfil:
        return

    vinculo_existente = db.query(auth_models.UsuarioPerfil).filter(
        auth_models.UsuarioPerfil.id_usuario == id_usuario,
        auth_models.UsuarioPerfil.id_perfil == perfil.id_perfil,
    ).first()

    if not vinculo_existente:
        db.add(auth_models.UsuarioPerfil(id_usuario=id_usuario, id_perfil=perfil.id_perfil))
        db.commit()


def criar_banco(forcar_templates=False):
    garantir_diretorio_banco()

    print("Criando tabelas no banco de dados SQLite...")
    Base.metadata.create_all(bind=engine)
    print("Tabelas verificadas/criadas!")

    db = SessionLocal()
    try:
        # 1. Popula a tabela PERFIS
        inicializar_perfis(db)

        # 2. Popula os TIPOS DE PRAZOS e GATILHOS
        inicializar_prazos_e_gatilhos(db, forcar_templates=forcar_templates)

        # 3. Popula a tabela DISCIPLINAS
        inicializar_disciplinas(db)

        # 4. Cria um usuário para cada perfil e faz o vínculo
        for perfil_info in PERFIS_PADRAO:
            nome_perfil = perfil_info["nome_perfil"]
            email_usuario = f"{nome_perfil.lower()}.ppgi@ic.ufal.br"

            usuario_db = db.query(auth_models.Usuario).filter(
                auth_models.Usuario.email == email_usuario
            ).first()

            if not usuario_db:
                print(f"Criando conta de usuário para o perfil {nome_perfil}...")
                usuario_db = user_repo.criar_usuario(db, email_usuario, "senha123")
                if usuario_db is None:
                    print(f"Não foi possível criar o usuário {email_usuario}.")
                    continue
                print(f"Usuário {nome_perfil} criado com sucesso! ID: {usuario_db.id_usuario}")
            else:
                print(f"Usuário {email_usuario} já existente.")

            vincular_perfil_usuario(db, usuario_db.id_usuario, nome_perfil)
            print(f"Perfil {nome_perfil} vinculado ao usuário {email_usuario} com sucesso!")

    finally:
        db.close()


if __name__ == "__main__":
    criar_banco(forcar_templates="--forcar-templates" in sys.argv)
