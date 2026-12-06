
"""
Diagnóstico técnico da coleta de notícias do MCom.

Projeto Rede de Acesso.

Verifica a disponibilidade dos dados diretamente
no HTML retornado pelo servidor, sem executar JavaScript.

Este script não modifica a base de notícias.
"""

import time
import re
import requests

from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser


BASE_URL = "https://www.gov.br/mcom/pt-br/noticias/2026"

MESES = [
    "setembro",
    "outubro",
    "novembro",
    "dezembro"
]

USER_AGENT = "RedeDeAcessoAcademico/1.0"

sessao = requests.Session()

sessao.headers.update(
    {
        "User-Agent": USER_AGENT
    }
)

INTERVALO = 1.0


# Verifica as orientações de acesso automatizado
def verificar_robots():

    url_robots = "https://www.gov.br/robots.txt"

    resposta = sessao.get(
        url_robots,
        timeout=30
    )

    resposta.raise_for_status()

    robots = RobotFileParser()

    robots.set_url(url_robots)

    robots.parse(
        resposta.text.splitlines()
    )

    return robots


def consultar_pagina(url, robots):

    if not robots.can_fetch(USER_AGENT, url):

        raise RuntimeError(
            f"Acesso automatizado não permitido: {url}"
        )

    intervalo = max(
        INTERVALO,
        robots.crawl_delay(USER_AGENT) or 0
    )

    taxa = robots.request_rate(USER_AGENT)

    if taxa and taxa.requests > 0:

        intervalo = max(
            intervalo,
            taxa.seconds / taxa.requests
        )

    time.sleep(intervalo)

    resposta = sessao.get(
        url,
        timeout=30
    )

    resposta.raise_for_status()

    if not robots.can_fetch(
        USER_AGENT,
        resposta.url
    ):

        raise RuntimeError(
            "O endereço final não permite acesso automatizado."
        )

    return resposta


# Extrai os mesmos elementos utilizados pelo coletor
def extrair_noticias(resposta):

    soup = BeautifulSoup(
        resposta.text,
        "html.parser"
    )

    artigos = soup.select(
        "article.entry"
    )

    noticias = []

    for artigo in artigos:

        link_tag = artigo.select_one(
            "span.summary a[href]"
        )

        if link_tag is None:

            continue

        titulo = link_tag.get_text(
            " ",
            strip=True
        )

        link = urljoin(
            resposta.url,
            link_tag["href"]
        )

        resumo_tag = artigo.select_one(
            "p.description.discreet"
        )

        resumo = (
            resumo_tag.get_text(" ", strip=True)
            if resumo_tag is not None
            else ""
        )

        if titulo:

            noticias.append(
                {
                    "titulo": titulo,
                    "link": link,
                    "resumo": resumo
                }
            )

    return artigos, noticias


# Verifica a data original na página individual
def verificar_publicacao(link, robots):

    resposta = consultar_pagina(
        link,
        robots
    )

    soup = BeautifulSoup(
        resposta.text,
        "html.parser"
    )

    bloco_data = soup.select_one(
        "span.documentPublished span.value"
    )

    if bloco_data is None:

        return None

    texto_data = bloco_data.get_text(
        " ",
        strip=True
    )

    resultado = re.search(
        r"\d{2}/\d{2}/\d{4}",
        texto_data
    )

    if resultado:

        return resultado.group()

    return None


def main():

    print("=" * 65)

    print("REDE DE ACESSO")

    print("DIAGNÓSTICO TÉCNICO DO WEB SCRAPING")

    print(
        "Data da execução:",
        datetime.now().astimezone().isoformat(
            timespec="seconds"
        )
    )

    print("=" * 65)

    print("\nVerificando robots.txt...")

    try:

        robots = verificar_robots()

        print("robots.txt consultado com sucesso.")

    except (
        requests.RequestException,
        RuntimeError
    ) as erro:

        print(
            "Não foi possível verificar as condições de acesso:",
            erro
        )

        print("Diagnóstico interrompido.")

        return


    resultados = []

    noticias_por_mes = {}


    # Diagnóstico das quatro páginas mensais
    for mes in MESES:

        url = f"{BASE_URL}/{mes}"

        print("\n" + "-" * 65)

        print("Mês:", mes)

        print("URL:", url)

        try:

            resposta = consultar_pagina(
                url,
                robots
            )

            artigos, noticias = extrair_noticias(
                resposta
            )

            noticias_por_mes[mes] = noticias

            print(
                "Status HTTP:",
                resposta.status_code
            )

            print(
                "URL final:",
                resposta.url
            )

            print(
                "Content-Type:",
                resposta.headers.get("Content-Type")
            )

            print(
                "Tamanho do HTML:",
                len(resposta.content),
                "bytes"
            )

            print(
                "Elementos article.entry:",
                len(artigos)
            )

            print(
                "Notícias extraídas diretamente do HTML:",
                len(noticias)
            )

            if noticias:

                exemplo = noticias[0]

                print(
                    "Exemplo de título:",
                    exemplo["titulo"]
                )

                print(
                    "Exemplo de resumo:",
                    exemplo["resumo"][:250]
                )

                print(
                    "Link:",
                    exemplo["link"]
                )

                data_publicacao = verificar_publicacao(
                    exemplo["link"],
                    robots
                )

                print(
                    "Data original de publicação:",
                    data_publicacao
                )

                if data_publicacao:

                    situacao = "VALIDADO"

                else:

                    situacao = "DATA NÃO LOCALIZADA"

            else:

                situacao = "SEM NOTÍCIAS EXTRAÍDAS"

            resultados.append(
                {
                    "mes": mes,
                    "noticias": len(noticias),
                    "situacao": situacao
                }
            )

        except (
            requests.RequestException,
            RuntimeError
        ) as erro:

            print(
                "Falha na consulta:",
                erro
            )

            resultados.append(
                {
                    "mes": mes,
                    "noticias": 0,
                    "situacao": "FALHA NA CONSULTA"
                }
            )


    # Verifica se a paginação retorna registros diferentes
    print("\n" + "=" * 65)

    print("DIAGNÓSTICO DA PAGINAÇÃO")

    url_pagina_2 = (
        f"{BASE_URL}/novembro?b_start:int=20"
    )

    primeira_pagina = noticias_por_mes.get(
        "novembro",
        []
    )

    if primeira_pagina:

        try:

            resposta = consultar_pagina(
                url_pagina_2,
                robots
            )

            _, segunda_pagina = extrair_noticias(
                resposta
            )

            links_pagina_1 = {
                noticia["link"]
                for noticia in primeira_pagina
            }

            links_pagina_2 = {
                noticia["link"]
                for noticia in segunda_pagina
            }

            novos_links = (
                links_pagina_2 - links_pagina_1
            )

            print(
                "Notícias na primeira página:",
                len(links_pagina_1)
            )

            print(
                "Notícias na segunda página:",
                len(links_pagina_2)
            )

            print(
                "Links novos na segunda página:",
                len(novos_links)
            )

            if novos_links:

                print(
                    "Paginação funcional: foram encontrados "
                    "registros diferentes."
                )

            else:

                print(
                    "A paginação não retornou novos registros."
                )

        except (
            requests.RequestException,
            RuntimeError
        ) as erro:

            print(
                "Falha no teste de paginação:",
                erro
            )

    else:

        print(
            "Primeira página indisponível. "
            "Não foi possível comparar a paginação."
        )


    # Resumo do diagnóstico
    print("\n" + "=" * 65)

    print("RESUMO DO DIAGNÓSTICO")

    for resultado in resultados:

        print(
            f"{resultado['mes']}: "
            f"{resultado['noticias']} notícias — "
            f"{resultado['situacao']}"
        )

    validados = [
        resultado
        for resultado in resultados
        if resultado["situacao"] == "VALIDADO"
    ]

    if validados:

        print(
            "\nCONCLUSÃO TÉCNICA:"
        )

        print(
            "Foram encontrados títulos, links e datas "
            "de publicação diretamente no HTML recebido."
        )

        print(
            "Para as páginas validadas, requests e "
            "BeautifulSoup são suficientes para extrair "
            "os dados necessários ao projeto."
        )

        print(
            "Não foi necessário executar JavaScript "
            "nem utilizar Selenium."
        )

    else:

        print(
            "\nNão foi possível comprovar a suficiência "
            "do BeautifulSoup nesta execução."
        )

    print(
        "\nNenhum arquivo CSV foi modificado."
    )


if __name__ == "__main__":

    main()
