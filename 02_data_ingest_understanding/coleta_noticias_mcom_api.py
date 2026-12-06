
"""
Rede de Acesso — Coleta de notícias pela API do MCom.

Projeto de Bloco — Inteligência Artificial Aplicada.

O coletor utiliza a API identificada durante a
investigação do portal com Selenium.

A coleta é realizada diretamente com Requests,
sem necessidade de abrir um navegador.

A base histórica original permanece preservada.
"""

import time
import requests
import pandas as pd

from datetime import datetime
from pathlib import Path
from collections import Counter
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser


# =====================================================
# CONFIGURAÇÕES
# =====================================================

ANO = 2026

MESES = {
    "setembro": 9,
    "outubro": 10,
    "novembro": 11,
    "dezembro": 12
}

BASE_API = (
    "https://www.gov.br/mcom/++api++/"
    f"pt-br/noticias/{ANO}"
)

BASE_PUBLICA = (
    "https://www.gov.br/mcom/"
    f"pt-br/noticias/{ANO}"
)

URL_ROBOTS = "https://www.gov.br/robots.txt"

USER_AGENT = "RedeDeAcessoAcademico/1.0"

TIMEOUT = 30

INTERVALO_MINIMO = 1.0

MAX_PAGINAS = 30

FUSO_HORARIO = "America/Sao_Paulo"

COLUNAS = [
    "titulo",
    "data",
    "resumo",
    "link"
]

PASTA_DADOS = (
    Path(__file__).resolve().parent / "data"
)

ARQUIVO_ORIGINAL = (
    PASTA_DADOS / "noticias_mcom_historico_tp3.csv"
)

ARQUIVO_CANDIDATO = (
    PASTA_DADOS / "noticias_mcom_api.csv"
)


sessao = requests.Session()

sessao.headers.update(
    {
        "User-Agent": USER_AGENT,
        "Accept": "application/json"
    }
)


# =====================================================
# VERIFICAÇÃO DE ACESSO
# =====================================================

def verificar_robots():

    resposta = sessao.get(
        URL_ROBOTS,
        headers={
            "Accept": "text/plain"
        },
        timeout=TIMEOUT,
        allow_redirects=False
    )

    if resposta.status_code != 200:

        raise RuntimeError(
            "Não foi possível verificar o robots.txt. "
            f"HTTP {resposta.status_code}."
        )

    robots = RobotFileParser()

    robots.set_url(URL_ROBOTS)

    robots.parse(
        resposta.text.splitlines()
    )

    return robots


def obter_intervalo(robots):

    intervalo = max(
        INTERVALO_MINIMO,
        robots.crawl_delay(USER_AGENT) or 0
    )

    taxa = robots.request_rate(USER_AGENT)

    if taxa and taxa.requests > 0:

        intervalo = max(
            intervalo,
            taxa.seconds / taxa.requests
        )

    return intervalo


# =====================================================
# CONSULTA À API
# =====================================================

def consultar_api(
    url,
    robots,
    intervalo,
    parametros=None
):

    endereco = urlparse(url)

    if (
        endereco.scheme != "https"
        or endereco.netloc != "www.gov.br"
        or not endereco.path.startswith(
            "/mcom/++api++/pt-br/noticias/"
        )
    ):

        raise RuntimeError(
            "Endereço fora do escopo autorizado."
        )

    requisicao = requests.Request(
        "GET",
        url,
        params=parametros
    ).prepare()

    if not robots.can_fetch(
        USER_AGENT,
        requisicao.url
    ):

        raise RuntimeError(
            "Consulta não permitida pelo robots.txt."
        )

    time.sleep(intervalo)

    resposta = sessao.get(
        url,
        params=parametros,
        timeout=TIMEOUT,
        allow_redirects=False
    )

    if resposta.status_code in (
        401,
        403,
        429
    ):

        raise RuntimeError(
            "Acesso restrito ou limitado. "
            f"HTTP {resposta.status_code}. "
            "Coleta interrompida."
        )

    if resposta.status_code != 200:

        raise RuntimeError(
            f"Falha na consulta: HTTP "
            f"{resposta.status_code}."
        )

    if "json" not in resposta.headers.get(
        "Content-Type",
        ""
    ).lower():

        raise RuntimeError(
            "A resposta não possui formato JSON."
        )

    dados = resposta.json()

    if not isinstance(dados, dict):

        raise RuntimeError(
            "Estrutura JSON inesperada."
        )

    if not isinstance(
        dados.get("items"),
        list
    ):

        raise RuntimeError(
            "Campo items ausente ou inválido."
        )

    if not isinstance(
        dados.get("items_total"),
        int
    ):

        raise RuntimeError(
            "Total de registros ausente ou inválido."
        )

    return dados, resposta.url


# =====================================================
# TRATAMENTO DAS NOTÍCIAS
# =====================================================

def converter_data(valor):

    data = pd.to_datetime(
        valor,
        errors="coerce",
        utc=True
    )

    if pd.isna(data):

        return None

    data = data.tz_convert(
        FUSO_HORARIO
    )

    return data


def tratar_noticia(item, mes):

    if item.get("@type") != "News Item":

        return None, "Tipo diferente de News Item"

    titulo = str(
        item.get("title") or ""
    ).strip()

    resumo = str(
        item.get("description") or ""
    ).strip()

    link = str(
        item.get("@id") or ""
    ).strip()

    data = converter_data(
        item.get("effective")
    )

    if not titulo or not link:

        return None, "Título ou link ausente"

    if not resumo:

        return None, "Resumo ausente"

    if data is None:

        return None, "Data efetiva inválida"

    endereco = urlparse(link)

    prefixo = (
        f"/mcom/pt-br/noticias/{ANO}/{mes}/"
    )

    if (
        endereco.scheme != "https"
        or endereco.netloc != "www.gov.br"
        or not endereco.path.startswith(prefixo)
    ):

        return None, "Link fora do recorte"

    if (
        data.year != ANO
        or data.month != MESES[mes]
    ):

        return None, "Data fora do mês consultado"

    hoje = pd.Timestamp.now(
        tz=FUSO_HORARIO
    )

    if data > hoje:

        return None, "Data futura"

    noticia = {
        "titulo": titulo,
        "data": data.strftime("%d/%m/%Y"),
        "resumo": resumo,
        "link": link
    }

    return noticia, None


# =====================================================
# COLETA COM PAGINAÇÃO
# =====================================================

def coletar_mes(
    mes,
    robots,
    intervalo
):

    url = f"{BASE_API}/{mes}"

    parametros = {
        "b_size": 25
    }

    paginas_visitadas = set()

    identificadores = set()

    noticias = []

    exclusoes = Counter()

    total_esperado = None

    total_recebido = 0

    numero_pagina = 0


    while url:

        numero_pagina += 1

        if numero_pagina > MAX_PAGINAS:

            raise RuntimeError(
                f"Limite de paginação atingido: {mes}."
            )

        dados, url_consultada = consultar_api(
            url,
            robots,
            intervalo,
            parametros
        )

        parametros = None

        if url_consultada in paginas_visitadas:

            raise RuntimeError(
                f"Página repetida identificada: {mes}."
            )

        paginas_visitadas.add(
            url_consultada
        )

        itens = dados["items"]

        total_atual = dados["items_total"]

        if total_esperado is None:

            total_esperado = total_atual

        elif total_atual != total_esperado:

            raise RuntimeError(
                "O total informado pela fonte mudou "
                "durante a coleta."
            )

        print(
            f"Página {numero_pagina}: "
            f"{len(itens)} itens recebidos "
            f"| Total informado: {total_esperado}"
        )

        total_recebido += len(itens)

        novos_identificadores = 0


        for item in itens:

            if not isinstance(item, dict):

                raise RuntimeError(
                    "Registro com estrutura inválida."
                )

            identificador = item.get("@id")

            if not identificador:

                raise RuntimeError(
                    "Registro sem identificador."
                )

            if identificador in identificadores:

                exclusoes["Item duplicado"] += 1

                continue

            identificadores.add(
                identificador
            )

            novos_identificadores += 1

            noticia, motivo = tratar_noticia(
                item,
                mes
            )

            if noticia is None:

                exclusoes[motivo] += 1

                continue

            noticias.append(noticia)


        if itens and novos_identificadores == 0:

            raise RuntimeError(
                "A paginação retornou somente "
                "registros já consultados."
            )


        paginacao = dados.get(
            "batching"
        ) or {}

        proxima = paginacao.get(
            "next"
        )

        if proxima:

            url_paginacao = urljoin(
                url_consultada,
                proxima
            )

            endereco = urlparse(
                url_paginacao
            )

            # A API retorna enderecos publicos
            # nas referencias de paginacao.
            # Mantemos o endpoint REST validado.

            caminho_publico = (
                f"/mcom/pt-br/noticias/{ANO}/{mes}"
            )

            caminho_api = (
                f"/mcom/++api++/pt-br/noticias/{ANO}/{mes}"
            )

            if (
                endereco.scheme != "https"
                or endereco.netloc != "www.gov.br"
            ):

                raise RuntimeError(
                    "Dominio de paginacao inesperado."
                )

            if endereco.path.rstrip("/") not in {
                caminho_publico,
                caminho_api
            }:

                raise RuntimeError(
                    "Caminho de paginacao fora do mes consultado."
                )

            if not endereco.query:

                raise RuntimeError(
                    "Parametros de paginacao ausentes."
                )

            url = (
                f"{BASE_API}/{mes}?"
                f"{endereco.query}"
            )

            if url in paginas_visitadas:

                raise RuntimeError(
                    "Ciclo de paginação detectado."
                )

        else:

            url = None


    if len(identificadores) != total_esperado:

        raise RuntimeError(
            f"Coleta incompleta em {mes}: "
            f"{len(identificadores)} itens únicos "
            f"de {total_esperado} informados."
        )


    print("\nResultado do mês:", mes)

    print("Páginas consultadas:", numero_pagina)

    print("Itens informados:", total_esperado)

    print("Itens recebidos:", total_recebido)

    print("Itens únicos:", len(identificadores))

    print("Notícias válidas:", len(noticias))

    print("Exclusões:", dict(exclusoes))


    resumo = {
        "mes": mes,
        "paginas": numero_pagina,
        "total_api": total_esperado,
        "recebidos": total_recebido,
        "unicos": len(identificadores),
        "validos": len(noticias),
        "excluidos": sum(exclusoes.values())
    }

    return noticias, resumo


# =====================================================
# COMPARAÇÃO COM A BASE HISTÓRICA
# =====================================================

def comparar_base_historica(df_novo):

    if not ARQUIVO_ORIGINAL.exists():

        print(
            "Base histórica não localizada."
        )

        return


    df_original = pd.read_csv(
        ARQUIVO_ORIGINAL,
        encoding="utf-8-sig",
        dtype=str
    )


    comparacao = df_original.merge(
        df_novo,
        on="link",
        how="inner",
        suffixes=("_historica", "_api"),
        validate="one_to_one"
    )


    divergencias = comparacao[
        comparacao["data_historica"]
        != comparacao["data_api"]
    ]


    links_originais = set(
        df_original["link"]
    )

    links_novos = set(
        df_novo["link"]
    )


    print("\n" + "=" * 65)

    print("COMPARAÇÃO COM A BASE HISTÓRICA")

    print(
        "Notícias na base histórica:",
        len(df_original)
    )

    print(
        "Notícias na nova base:",
        len(df_novo)
    )

    print(
        "Links presentes nas duas bases:",
        len(comparacao)
    )

    print(
        "Links adicionais:",
        len(links_novos - links_originais)
    )

    print(
        "Links históricos não encontrados:",
        len(links_originais - links_novos)
    )

    print(
        "Datas divergentes nos links coincidentes:",
        len(divergencias)
    )


    if not divergencias.empty:

        print("\nExemplos de divergências:")

        print(
            divergencias[
                [
                    "titulo_historica",
                    "data_historica",
                    "data_api"
                ]
            ].head(10).to_string(index=False)
        )


# =====================================================
# EXECUÇÃO PRINCIPAL
# =====================================================

def main():

    print("=" * 65)

    print("REDE DE ACESSO")

    print("COLETA DE NOTÍCIAS — API MCOM")

    print(
        "Data:",
        datetime.now().astimezone().isoformat(
            timespec="seconds"
        )
    )

    print("=" * 65)


    robots = verificar_robots()

    intervalo = obter_intervalo(
        robots
    )

    print(
        "Intervalo mínimo entre consultas:",
        intervalo,
        "segundo(s)"
    )


    todas_noticias = []

    resumos = []


    # Coleta os quatro meses.
    # Qualquer falha interrompe a geração do CSV.
    for mes in MESES:

        print("\n" + "-" * 65)

        print("COLETANDO:", mes.upper())

        noticias, resumo = coletar_mes(
            mes,
            robots,
            intervalo
        )

        todas_noticias.extend(
            noticias
        )

        resumos.append(
            resumo
        )


    df_noticias = pd.DataFrame(
        todas_noticias,
        columns=COLUNAS
    )


    if df_noticias.empty:

        raise RuntimeError(
            "Nenhuma notícia válida foi coletada."
        )


    duplicidades = df_noticias[
        "link"
    ].duplicated().sum()

    df_noticias = df_noticias.drop_duplicates(
        subset=["link"]
    )


    df_noticias["data"] = pd.to_datetime(
        df_noticias["data"],
        format="%d/%m/%Y",
        errors="raise"
    )


    df_noticias = df_noticias.sort_values(
        by=["data", "link"],
        ascending=[False, True]
    ).reset_index(drop=True)


    data_minima = df_noticias["data"].min()

    data_maxima = df_noticias["data"].max()


    print("\n" + "=" * 65)

    print("RESUMO CONSOLIDADO DA COLETA")

    print(
        pd.DataFrame(
            resumos
        ).to_string(index=False)
    )


    print("\nTotal de notícias:", len(df_noticias))

    print("Dimensões:", df_noticias.shape)

    print(
        "Duplicidades removidas:",
        duplicidades
    )

    print(
        "Data inicial:",
        data_minima.strftime("%d/%m/%Y")
    )

    print(
        "Data final:",
        data_maxima.strftime("%d/%m/%Y")
    )

    print("\nValores ausentes:")

    print(
        df_noticias.isna().sum()
    )


    print("\nNotícias por mês:")

    print(
        df_noticias["data"]
        .dt.strftime("%m/%Y")
        .value_counts()
        .sort_index()
    )


    df_noticias["data"] = (
        df_noticias["data"]
        .dt.strftime("%d/%m/%Y")
    )


    comparar_base_historica(
        df_noticias
    )


    PASTA_DADOS.mkdir(
        parents=True,
        exist_ok=True
    )


    # Salva primeiro em um arquivo temporário.
    arquivo_temporario = (
        ARQUIVO_CANDIDATO.with_suffix(".tmp")
    )

    df_noticias.to_csv(
        arquivo_temporario,
        index=False,
        encoding="utf-8-sig"
    )

    arquivo_temporario.replace(
        ARQUIVO_CANDIDATO
    )


    print("\n" + "=" * 65)

    print("COLETA CONCLUÍDA")

    print(
        "Nova base candidata:",
        ARQUIVO_CANDIDATO
    )

    print(
        "Base original preservada:",
        ARQUIVO_ORIGINAL
    )

    print(
        "\nA nova base deve ser validada "
        "antes de substituir o arquivo "
        "utilizado pela aplicação."
    )


if __name__ == "__main__":

    try:

        main()

    except (
        requests.RequestException,
        RuntimeError,
        ValueError,
        OSError
    ) as erro:

        print(
            "\nCOLETA INTERROMPIDA:",
            erro
        )

        print(
            "A base histórica não foi modificada."
        )

        raise SystemExit(1)

    finally:

        sessao.close()
