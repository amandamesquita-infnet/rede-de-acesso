
import asyncio
import logging
import time

from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock
from typing import Literal

import pandas as pd

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from pydantic import BaseModel, ConfigDict, Field

from src.analisador_llm import (
    analisar_texto,
    carregar_analisador,
)


# Configuração dos logs
logging.basicConfig(level=logging.INFO)

log = logging.getLogger("rede_de_acesso")


# Configuração do processamento local
TIMEOUT_INFERENCIA = 20.0

MOTORES = {}

BLOQUEIO_MODELO = Lock()


# Categorias permitidas na análise
Categoria = Literal[
    "RADIODIFUSAO",
    "CONECTIVIDADE_INFRAESTRUTURA",
    "ENDERECAMENTO_CORREIOS",
    "INCLUSAO_CAPACITACAO_DIGITAL",
    "USO_E_SETOR_DE_TELECOMUNICACOES",
    "GESTAO_POLITICAS_PUBLICAS",
]


# Caminhos das bases de dados
PASTA_DADOS = (
    Path(__file__).parent
    / "02_data_ingest_understanding"
    / "data"
)

CAMINHO_DADOS = PASTA_DADOS / "dados_integrados.csv"

CAMINHO_NOTICIAS = PASTA_DADOS / "noticias_mcom.csv"


def carregar_dados():

    return pd.read_csv(
        CAMINHO_DADOS,
        dtype={"codigo_ibge": str}
    )


# Gerenciamento do ciclo de vida da aplicação
@asynccontextmanager
async def lifespan(_: FastAPI):

    executor = ThreadPoolExecutor(
        max_workers=1,
        thread_name_prefix="modelo_local"
    )

    MOTORES["executor"] = executor

    try:

        try:

            log.info("Carregando modelo local...")

            MOTORES["analise"] = carregar_analisador()

            log.info("Modelo local carregado.")

        except (
            OSError,
            ValueError,
            RuntimeError
        ) as falha:

            MOTORES["analise"] = None

            log.error(
                "Modelo não carregado: %s",
                falha
            )

        yield

    finally:

        # Aguarda o encerramento das inferências em andamento.
        await asyncio.to_thread(
            executor.shutdown,
            wait=True,
            cancel_futures=True
        )

        MOTORES.clear()

        log.info("Recursos da API liberados.")


app = FastAPI(
    title="Rede de Acesso API",
    description=(
        "API para consulta de indicadores municipais "
        "de acesso à internet, renda, notícias e "
        "classificação temática de textos."
    ),
    version="1.2.0",
    lifespan=lifespan
)


# ====================================
# MODELOS PYDANTIC
# ====================================


class StatusAPI(BaseModel):

    projeto: str
    status: str
    documentacao: str
    modelo_carregado: bool


class Noticia(BaseModel):

    titulo: str
    data: str
    resumo: str
    link: str


class ListaNoticias(BaseModel):

    quantidade: int
    noticias: list[Noticia]


class Municipio(BaseModel):

    codigo_ibge: str
    municipio: str
    percentual_sem_internet: float
    renda_mediana_per_capita: float


class ListaMunicipios(BaseModel):

    quantidade: int
    municipios: list[Municipio]


class ConsultaComparacao(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    codigos_ibge: list[str] = Field(
        min_length=1
    )


class PedidoAnalise(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    texto: str = Field(
        min_length=10,
        max_length=5000,
        description=(
            "Texto a ser classificado, contendo "
            "entre 10 e 5.000 caracteres."
        )
    )


class ResultadoAnalise(BaseModel):

    tipo_analise: Literal["classificacao"]

    texto: str

    categoria_sugerida: Categoria

    confianca: float = Field(
        ge=0,
        le=1,
        description=(
            "Pontuação atribuída à categoria sugerida. "
            "Não representa probabilidade calibrada de acerto."
        )
    )

    pontuacoes: dict[str, float]

    motor: str


# Contratos padronizados de erro
class RespostaErro(BaseModel):

    detail: str
    codigo: str


class CampoInvalido(BaseModel):

    campo: str
    mensagem: str
    tipo: str


class ErroValidacao(RespostaErro):

    erros: list[CampoInvalido]


# ====================================
# TRATAMENTO DE EXCEÇÕES
# ====================================


@app.exception_handler(RequestValidationError)
async def erro_validacao(
    _: Request,
    erro: RequestValidationError
):

    erros = []

    mensagens = {
        "missing": "Campo obrigatório não informado.",
        "string_too_short": "O texto deve ter pelo menos 10 caracteres.",
        "string_too_long": "O texto deve ter no máximo 5.000 caracteres.",
        "string_type": "O campo deve conter um texto.",
        "extra_forbidden": "Campo adicional não permitido.",
        "list_type": "O campo deve conter uma lista.",
        "too_short": "A lista deve conter pelo menos um elemento.",
        "json_invalid": "O corpo da requisição contém JSON inválido."
    }

    for item in erro.errors():

        tipo = item["type"]

        campo = ".".join(
            str(parte)
            for parte in item["loc"]
        )

        erros.append(
            {
                "campo": campo,
                "mensagem": mensagens.get(
                    tipo,
                    "O campo possui um valor inválido."
                ),
                "tipo": tipo
            }
        )

    log.warning(
        "Entrada inválida: %d erro(s) de validação.",
        len(erros)
    )

    return JSONResponse(
        status_code=422,
        content={
            "detail": (
                "Os dados enviados não atendem "
                "aos critérios de validação."
            ),
            "codigo": "ENTRADA_INVALIDA",
            "erros": erros
        }
    )


@app.exception_handler(Exception)
async def erro_interno(
    _: Request,
    erro: Exception
):

    log.error(
        "Erro interno não tratado.",
        exc_info=(
            type(erro),
            erro,
            erro.__traceback__
        )
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": (
                "Ocorreu um erro interno inesperado."
            ),
            "codigo": "ERRO_INTERNO"
        }
    )


# ====================================
# FUNÇÕES AUXILIARES
# ====================================


def converter_municipios(df):

    return [
        {
            "codigo_ibge": str(linha["codigo_ibge"]),
            "municipio": linha["municipio"],
            "percentual_sem_internet": float(
                linha["percentual_sem_internet"]
            ),
            "renda_mediana_per_capita": float(
                linha["renda_mediana_per_capita"]
            )
        }
        for _, linha in df.iterrows()
    ]


def liberar_modelo(_):

    # O bloqueio somente é liberado quando a
    # inferência termina efetivamente.
    BLOQUEIO_MODELO.release()


def verificar_inferencia_concluida(tarefa):

    # Recupera eventuais exceções de uma inferência
    # concluída depois do timeout da requisição.
    if not tarefa.cancelled():

        erro = tarefa.exception()

        if erro is not None:

            log.error(
                "Falha durante a inferência local: %s",
                type(erro).__name__
            )


# ====================================
# ROTAS DE CONSULTA
# ====================================


@app.get(
    "/",
    response_model=StatusAPI,
    summary="Verificar disponibilidade da API"
)
def inicio():

    return {
        "projeto": "Rede de Acesso",
        "status": "API disponível",
        "documentacao": "/docs",
        "modelo_carregado": (
            MOTORES.get("analise") is not None
        )
    }


@app.get(
    "/noticias",
    response_model=ListaNoticias,
    summary="Listar notícias coletadas"
)
def listar_noticias():

    df = pd.read_csv(CAMINHO_NOTICIAS)

    df = df.fillna("")

    noticias = df.to_dict(
        orient="records"
    )

    return {
        "quantidade": len(noticias),
        "noticias": noticias
    }


@app.get(
    "/municipios",
    response_model=ListaMunicipios,
    summary="Listar indicadores municipais"
)
def listar_municipios():

    df = carregar_dados()

    municipios = converter_municipios(df)

    return {
        "quantidade": len(municipios),
        "municipios": municipios
    }


@app.get(
    "/municipios/{codigo_ibge}",
    response_model=Municipio,
    summary="Consultar município pelo código IBGE",
    responses={
        404: {
            "description": "Município não encontrado."
        }
    }
)
def consultar_municipio(codigo_ibge: str):

    df = carregar_dados()

    resultado = df[
        df["codigo_ibge"] == codigo_ibge
    ]

    if resultado.empty:

        raise HTTPException(
            status_code=404,
            detail="Município não encontrado."
        )

    return converter_municipios(resultado)[0]


@app.post(
    "/comparacao",
    response_model=ListaMunicipios,
    summary="Comparar indicadores de municípios",
    responses={
        422: {
            "model": ErroValidacao,
            "description": "Entrada inválida."
        }
    }
)
def comparar_municipios(
    consulta: ConsultaComparacao
):

    df = carregar_dados()

    resultado = df[
        df["codigo_ibge"].isin(
            consulta.codigos_ibge
        )
    ]

    municipios = converter_municipios(resultado)

    return {
        "quantidade": len(municipios),
        "municipios": municipios
    }


# ====================================
# ROTA DE PROCESSAMENTO COM MODELO LOCAL
# ====================================


@app.post(
    "/processar_texto",
    response_model=ResultadoAnalise,
    summary="Classificar texto com modelo local",
    description=(
        "Executa classificação temática zero-shot "
        "com o modelo multilingual MiniLM. "
        "O tempo limite de espera pela inferência "
        "é de 20 segundos."
    ),
    responses={
        422: {
            "model": ErroValidacao,
            "description": "Texto ou estrutura inválida."
        },
        500: {
            "model": RespostaErro,
            "description": "Erro interno inesperado."
        },
        503: {
            "model": RespostaErro,
            "description": "Modelo indisponível ou ocupado."
        },
        504: {
            "model": RespostaErro,
            "description": "Tempo limite de inferência excedido."
        }
    }
)
async def processar_texto(
    pedido: PedidoAnalise
):

    analisador = MOTORES.get("analise")

    executor = MOTORES.get("executor")

    if analisador is None or executor is None:

        return JSONResponse(
            status_code=503,
            content={
                "detail": (
                    "O modelo de análise está indisponível. "
                    "As demais rotas da API continuam funcionando."
                ),
                "codigo": "MODELO_INDISPONIVEL"
            }
        )

    # Impede que uma segunda inferência seja iniciada
    # enquanto o modelo estiver ocupado.
    if not BLOQUEIO_MODELO.acquire(blocking=False):

        log.warning(
            "Nova inferência recusada: modelo ocupado."
        )

        return JSONResponse(
            status_code=503,
            content={
                "detail": (
                    "O modelo está processando outra solicitação. "
                    "Tente novamente."
                ),
                "codigo": "MODELO_OCUPADO"
            }
        )

    inicio_processamento = time.perf_counter()

    try:

        # A inferência ocorre em uma thread dedicada.
        # As outras rotas permanecem disponíveis.
        tarefa_thread = executor.submit(
            analisar_texto,
            analisador,
            pedido.texto
        )

    except BaseException:

        BLOQUEIO_MODELO.release()

        raise

    # O bloqueio não é liberado pelo timeout HTTP.
    # É liberado somente quando a thread termina.
    tarefa_thread.add_done_callback(
        liberar_modelo
    )

    tarefa_async = asyncio.wrap_future(
        tarefa_thread
    )

    tarefa_async.add_done_callback(
        verificar_inferencia_concluida
    )

    # Aguarda o resultado sem cancelar a inferência
    # quando o tempo limite for excedido.
    concluidas, _ = await asyncio.wait(
        {tarefa_async},
        timeout=TIMEOUT_INFERENCIA
    )

    if not concluidas:

        log.warning(
            "HTTP 504 - Limite de %.1f segundos excedido.",
            TIMEOUT_INFERENCIA
        )

        return JSONResponse(
            status_code=504,
            content={
                "detail": (
                    "A análise excedeu o tempo limite "
                    "de processamento. Tente novamente "
                    "após a conclusão da inferência."
                ),
                "codigo": "TIMEOUT_INFERENCIA"
            }
        )

    resultado = tarefa_async.result()

    duracao = (
        time.perf_counter() - inicio_processamento
    )

    log.info(
        "Inferência concluída em %.3f segundos. Categoria: %s",
        duracao,
        resultado["categoria_sugerida"]
    )

    return {
        "tipo_analise": "classificacao",
        "texto": pedido.texto,
        "categoria_sugerida": resultado[
            "categoria_sugerida"
        ],
        "confianca": resultado[
            "confianca"
        ],
        "pontuacoes": resultado[
            "pontuacoes"
        ],
        "motor": (
            "multilingual-MiniLMv2-L6-mnli-xnli"
        )
    }
