"""
Parsing, higienização e classificação do CSV de discentes exportado do SIGAA.

Etapa somente de LEITURA: nenhuma escrita no banco. A única consulta é um SELECT
das matrículas já cadastradas, para separar "novos" de "já cadastrados".

Camadas:
- parsear_csv(): puro (bytes -> linhas válidas + erros). Não conhece o banco.
- gerar_preview_importacao(): chama parsear_csv e classifica com uma consulta ao banco.

Este módulo não conhece HTTP: arquivo ilegível ou sem colunas obrigatórias lança
ArquivoImportacaoInvalido e a rota escolhe o status code (sugestão: 422).
"""

import csv
import io
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.people import models
from app.people.enums import StatusEstudanteEnum
from app.automation.schemas import (
    DiscenteImportacaoErro,
    DiscenteImportacaoJaCadastrado,
    DiscenteImportacaoNovo,
    ImportacaoDiscentePreviewResponse,
)

# --------------------------------------------------------------------------
# CONFIGURAÇÃO
# --------------------------------------------------------------------------

# utf-8-sig já aceita UTF-8 com e sem BOM. cp1252 vem antes de latin-1 porque
# cobre os caracteres extras do Windows (aspas curvas, "–"). latin-1 nunca falha
# (todo byte é válido), então funciona como último recurso.
CODIFICACOES = ("utf-8-sig", "cp1252", "latin-1")
DELIMITADORES = (";", ",", "\t")

TAM_MAX_MATRICULA = 20   # models.Estudante.matricula
TAM_MAX_NOME = 100       # models.Estudante.nome_discente

# Chaves já normalizadas (ver _normalizar_chave).
COLUNAS_OBRIGATORIAS = ("matricula", "nome", "curso", "status")

# Termos (normalizados) que o texto de "Curso" precisa conter para pertencer ao PPGI.
# ASSUNÇÃO: confirmar com a Secretaria como o SIGAA grafa o curso (ex.: "MESTRADO EM INFORMATICA").
TERMOS_CURSO_ACEITOS = ("INFORMATICA",)

PARTICULAS_MINUSCULAS = {"da", "de", "do", "das", "dos", "e", "di", "du"}

# Aliases do texto do SIGAA -> membro do enum. Os nomes/valores do próprio enum
# já são aceitos automaticamente (ver _MAPA_STATUS).
ALIASES_STATUS = {
    "ATIVA": StatusEstudanteEnum.ATIVO,
    "TRANCADA": StatusEstudanteEnum.TRANCADO,
    "DESLIGADA": StatusEstudanteEnum.DESLIGADO,
    "TITULADA": StatusEstudanteEnum.TITULADO,
    "POS-DEFESA": StatusEstudanteEnum.POS_DEFESA,
}

TAMANHO_LOTE_CONSULTA = 500  # evita estourar o limite de variáveis do SQLite


class ArquivoImportacaoInvalido(ValueError):
    """Arquivo vazio, ilegível ou sem as colunas obrigatórias (rota -> 422)."""


# --------------------------------------------------------------------------
# NORMALIZAÇÃO
# --------------------------------------------------------------------------

def _sem_acentos(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def _normalizar_chave(texto: str) -> str:
    """'  Matrícula ' -> 'matricula' (sem acento, minúsculo, espaços colapsados)."""
    return re.sub(r"\s+", " ", _sem_acentos(texto).strip().lower())


def _normalizar_status(texto: str) -> str:
    """'Pós Defesa' / 'pos_defesa' -> 'POS DEFESA'."""
    return re.sub(r"[\s_]+", " ", _sem_acentos(texto).strip().upper())


def _montar_mapa_status() -> Dict[str, StatusEstudanteEnum]:
    mapa: Dict[str, StatusEstudanteEnum] = {}
    for membro in StatusEstudanteEnum:
        mapa[_normalizar_status(membro.name)] = membro    # "POS DEFESA"
        mapa[_normalizar_status(membro.value)] = membro   # "PÓS DEFESA" -> "POS DEFESA"
    for alias, membro in ALIASES_STATUS.items():
        mapa[_normalizar_status(alias)] = membro
    return mapa


_MAPA_STATUS = _montar_mapa_status()


def _capitalizar_nome(nome: str) -> str:
    """'MARIA DA SILVA-souza' -> 'Maria da Silva-Souza' (partículas ficam minúsculas)."""
    palavras = re.sub(r"\s+", " ", nome.strip()).lower().split(" ")
    resultado = []
    for i, palavra in enumerate(palavras):
        if i > 0 and palavra in PARTICULAS_MINUSCULAS:
            resultado.append(palavra)
        else:
            resultado.append("-".join(p.capitalize() for p in palavra.split("-")))
    return " ".join(resultado)


# --------------------------------------------------------------------------
# LEITURA DO ARQUIVO
# --------------------------------------------------------------------------

def _decodificar(conteudo: bytes) -> Tuple[str, str]:
    """Devolve (texto, codificação usada). Tenta cada codificação em ordem."""
    for codificacao in CODIFICACOES:
        try:
            return conteudo.decode(codificacao), codificacao
        except UnicodeDecodeError:
            continue
    # Inalcançável (latin-1 decodifica qualquer byte), mas deixa o contrato explícito.
    raise ArquivoImportacaoInvalido("Não foi possível decodificar o arquivo.")


def _detectar_delimitador(texto: str) -> str:
    """
    Escolhe o delimitador mais frequente no cabeçalho (primeira linha não vazia).
    Mais previsível que csv.Sniffer para arquivos de poucas colunas.
    """
    cabecalho = next((l for l in texto.splitlines() if l.strip()), "")
    contagens = {d: cabecalho.count(d) for d in DELIMITADORES}
    melhor = max(contagens, key=contagens.get)
    if contagens[melhor] == 0:
        raise ArquivoImportacaoInvalido(
            "Delimitador não identificado. Use ';', ',' ou tabulação."
        )
    return melhor


def _mapear_colunas(cabecalho: List[str]) -> Dict[str, int]:
    """{chave normalizada: índice}. Se a coluna se repetir, vale a primeira."""
    indices: Dict[str, int] = {}
    for i, nome in enumerate(cabecalho):
        indices.setdefault(_normalizar_chave(nome), i)

    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in indices]
    if faltando:
        raise ArquivoImportacaoInvalido(
            "Colunas obrigatórias ausentes: " + ", ".join(faltando)
            + ". Esperado: Matrícula, Nome, Curso, Status."
        )
    return indices


# --------------------------------------------------------------------------
# PARSING (sem banco)
# --------------------------------------------------------------------------

@dataclass
class ResultadoParsing:
    codificacao: str
    delimitador: str
    total_linhas_lidas: int = 0
    validos: List[dict] = field(default_factory=list)   # {linha, matricula, nome, status_atual}
    erros: List[dict] = field(default_factory=list)     # {linha, matricula, nome, motivo_erro}


def _validar_linha(
    linha: int, celulas: List[str], colunas: Dict[str, int], vistos: Dict[str, int],
    termos_curso: Tuple[str, ...], rejeitar_curso_divergente: bool,
) -> Tuple[Optional[dict], Optional[dict]]:
    """Devolve (linha_valida, None) ou (None, erro). Nunca lança por dado ruim."""

    def valor(chave: str) -> str:
        i = colunas[chave]
        return celulas[i].strip() if i < len(celulas) else ""

    matricula = valor("matricula")
    nome_bruto = valor("nome")
    curso = valor("curso")
    status_txt = valor("status")

    nome = _capitalizar_nome(nome_bruto) if nome_bruto else ""

    def erro(motivo: str) -> Tuple[None, dict]:
        return None, {
            "linha": linha,
            "matricula": matricula or None,
            "nome": nome or None,
            "motivo_erro": motivo,
        }

    # Coleta todos os problemas da linha para o usuário corrigir de uma vez.
    problemas: List[str] = []

    if not matricula:
        problemas.append("Matrícula obrigatória.")
    elif len(matricula) > TAM_MAX_MATRICULA:
        problemas.append(f"Matrícula excede {TAM_MAX_MATRICULA} caracteres.")

    if not nome:
        problemas.append("Nome obrigatório.")
    elif len(nome) > TAM_MAX_NOME:
        problemas.append(f"Nome excede {TAM_MAX_NOME} caracteres.")

    status_enum = None
    if not status_txt:
        problemas.append("Status obrigatório.")
    else:
        status_enum = _MAPA_STATUS.get(_normalizar_status(status_txt))
        if status_enum is None:
            problemas.append(f"Status não reconhecido: '{status_txt}'.")

    if rejeitar_curso_divergente:
        curso_norm = _normalizar_status(curso)
        if not curso:
            problemas.append("Curso obrigatório.")
        elif not any(t in curso_norm for t in termos_curso):
            problemas.append(f"Curso '{curso}' não pertence ao programa.")

    # Duplicidade dentro do arquivo: a 1ª ocorrência da matrícula prevalece,
    # mesmo que ela própria tenha erro; as seguintes são rejeitadas.
    if matricula:
        if matricula in vistos:
            problemas.append(
                f"Matrícula duplicada no arquivo (primeira ocorrência na linha {vistos[matricula]})."
            )
        else:
            vistos[matricula] = linha

    if problemas:
        return erro(" ".join(problemas))

    return {
        "linha": linha,
        "matricula": matricula,
        "nome": nome,
        "status_atual": status_enum,
    }, None


def parsear_csv(
    conteudo: bytes,
    termos_curso: Tuple[str, ...] = TERMOS_CURSO_ACEITOS,
    rejeitar_curso_divergente: bool = True,
) -> ResultadoParsing:
    """
    Lê o CSV e separa linhas válidas e rejeitadas. Não toca no banco.
    Erro de linha nunca interrompe a leitura; erro de arquivo lança ArquivoImportacaoInvalido.
    """
    if not conteudo or not conteudo.strip():
        raise ArquivoImportacaoInvalido("Arquivo vazio.")

    texto, codificacao = _decodificar(conteudo)
    delimitador = _detectar_delimitador(texto)
    leitor = csv.reader(io.StringIO(texto, newline=""), delimiter=delimitador)

    cabecalho = next((l for l in leitor if any(c.strip() for c in l)), None)
    if cabecalho is None:
        raise ArquivoImportacaoInvalido("Arquivo sem cabeçalho.")
    colunas = _mapear_colunas(cabecalho)

    resultado = ResultadoParsing(codificacao=codificacao, delimitador=delimitador)
    vistos: Dict[str, int] = {}

    for celulas in leitor:
        if not any(c.strip() for c in celulas):
            continue  # linha em branco
        resultado.total_linhas_lidas += 1
        linha = leitor.line_num  # número real da linha no arquivo (cabeçalho = 1)
        try:
            valida, erro = _validar_linha(
                linha, celulas, colunas, vistos, termos_curso, rejeitar_curso_divergente
            )
        except Exception as exc:  # defesa final: uma linha ruim não derruba o arquivo
            valida, erro = None, {
                "linha": linha, "matricula": None, "nome": None,
                "motivo_erro": f"Erro inesperado ao processar a linha: {exc.__class__.__name__}.",
            }
        if valida:
            resultado.validos.append(valida)
        else:
            resultado.erros.append(erro)

    return resultado


# --------------------------------------------------------------------------
# CATEGORIZAÇÃO PARA PRÉ-VISUALIZAÇÃO (somente SELECT)
# --------------------------------------------------------------------------

def _buscar_nomes_por_matricula(db: Session, matriculas: List[str]) -> Dict[str, str]:
    """{matricula: nome_discente} das matrículas já existentes, em lotes."""
    existentes: Dict[str, str] = {}
    for i in range(0, len(matriculas), TAMANHO_LOTE_CONSULTA):
        lote = matriculas[i:i + TAMANHO_LOTE_CONSULTA]
        linhas = (
            db.query(models.Estudante.matricula, models.Estudante.nome_discente)
            .filter(models.Estudante.matricula.in_(lote))
            .all()
        )
        existentes.update({m: n for m, n in linhas})
    return existentes


def gerar_preview_importacao(
    db: Session,
    conteudo: bytes,
    termos_curso: Tuple[str, ...] = TERMOS_CURSO_ACEITOS,
    rejeitar_curso_divergente: bool = True,
) -> ImportacaoDiscentePreviewResponse:
    """Faz o parsing e classifica em novos / ja_cadastrados / com_erro. Não persiste nada."""
    parsing = parsear_csv(conteudo, termos_curso, rejeitar_curso_divergente)

    existentes = _buscar_nomes_por_matricula(db, [v["matricula"] for v in parsing.validos])

    novos: List[DiscenteImportacaoNovo] = []
    ja_cadastrados: List[DiscenteImportacaoJaCadastrado] = []

    for v in parsing.validos:
        nome_sistema = existentes.get(v["matricula"])
        if nome_sistema is None:
            novos.append(DiscenteImportacaoNovo(**v))
        else:
            ja_cadastrados.append(DiscenteImportacaoJaCadastrado(
                linha=v["linha"],
                matricula=v["matricula"],
                nome_csv=v["nome"],
                nome_sistema=nome_sistema,
                status_csv=v["status_atual"],
            ))
    com_erro = [DiscenteImportacaoErro(**e) for e in parsing.erros]

    return ImportacaoDiscentePreviewResponse(
        codificacao_detectada=parsing.codificacao,
        delimitador_detectado="TAB" if parsing.delimitador == "\t" else parsing.delimitador,
        total_linhas_lidas=parsing.total_linhas_lidas,
        total_novos=len(novos),
        total_ja_cadastrados=len(ja_cadastrados),
        total_com_erro=len(com_erro),
        novos=novos,
        ja_cadastrados=ja_cadastrados,
        com_erro=com_erro,
    )