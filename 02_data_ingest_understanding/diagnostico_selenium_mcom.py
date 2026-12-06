
"""
Rede de Acesso — Diagnóstico com Selenium.

Objetivos:
1. Investigar o carregamento dinâmico das notícias.
2. Examinar o HTML após a execução de JavaScript.
3. Identificar possíveis endpoints públicos de dados.
4. Avaliar a necessidade técnica do Selenium.

Não modifica os arquivos CSV existentes.
"""

import json
import time
import requests

from datetime import datetime
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import (
    TimeoutException,
    WebDriverException
)


URL = (
    "https://www.gov.br/mcom/pt-br/"
    "noticias/2026/novembro"
)

URL_ROBOTS = "https://www.gov.br/robots.txt"

USER_AGENT = "RedeDeAcessoAcademico/1.0"

PREFIXO_NOTICIAS = (
    "/mcom/pt-br/noticias/2026/"
)


def verificar_acesso():

    resposta = requests.get(
        URL_ROBOTS,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/plain"
        },
        timeout=30
    )

    print(
        "Status do robots.txt:",
        resposta.status_code
    )

    if resposta.status_code != 200:

        print(
            "Não foi possível verificar as condições "
            "de acesso automatizado."
        )

        return False

    robots = RobotFileParser()

    robots.set_url(URL_ROBOTS)

    robots.parse(
        resposta.text.splitlines()
    )

    permitido = robots.can_fetch(
        USER_AGENT,
        URL
    )

    print(
        "Acesso indicado como permitido:",
        permitido
    )

    if permitido:

        intervalo = max(
            1.0,
            robots.crawl_delay(USER_AGENT) or 0
        )

        taxa = robots.request_rate(USER_AGENT)

        if taxa and taxa.requests > 0:

            intervalo = max(
                intervalo,
                taxa.seconds / taxa.requests
            )

        time.sleep(intervalo)

    return permitido


def localizar_noticias(html):

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    noticias = {}

    for tag in soup.select("a[href]"):

        link = urljoin(
            URL,
            tag["href"]
        )

        endereco = urlparse(link)

        if endereco.hostname != "www.gov.br":

            continue

        if not endereco.path.startswith(
            PREFIXO_NOTICIAS
        ):

            continue

        caminho = endereco.path[
            len(PREFIXO_NOTICIAS):
        ].strip("/")

        partes = caminho.split("/")

        if len(partes) != 2:

            continue

        if partes[0] != "novembro":

            continue

        titulo = tag.get_text(
            " ",
            strip=True
        )

        if len(titulo) < 15:

            continue

        noticias[link] = {
            "titulo": titulo,
            "link": link,
            "classes": tag.get("class", []),
            "tag": tag
        }

    return soup, noticias


def investigar_requisicoes(driver):

    print("\n=== REQUISIÇÕES DE DADOS ===")

    encontrados = set()

    eventos = driver.get_log(
        "performance"
    )

    for evento in eventos:

        try:

            mensagem = json.loads(
                evento["message"]
            )["message"]

        except (
            ValueError,
            KeyError,
            TypeError
        ):

            continue

        if mensagem.get("method") != (
            "Network.responseReceived"
        ):

            continue

        parametros = mensagem.get(
            "params",
            {}
        )

        resposta = parametros.get(
            "response",
            {}
        )

        url = resposta.get(
            "url",
            ""
        )

        mime = resposta.get(
            "mimeType",
            ""
        )

        tipo = parametros.get(
            "type",
            ""
        )

        status = resposta.get(
            "status"
        )

        endereco = urlparse(url)

        host = endereco.hostname or ""

        if not (
            host == "gov.br"
            or host.endswith(".gov.br")
        ):

            continue

        if not (
            tipo in ("XHR", "Fetch")
            or "json" in mime.lower()
        ):

            continue

        # Exibe apenas o endereço sem parâmetros,
        # evitando registrar tokens ou identificadores.
        url_segura = (
            f"{endereco.scheme}://"
            f"{endereco.netloc}"
            f"{endereco.path}"
        )

        if url_segura in encontrados:

            continue

        encontrados.add(url_segura)

        print("\nEndpoint candidato:", url_segura)

        print("Status:", status)

        print("Tipo:", tipo)

        print("Formato:", mime)

        print(
            "Possui parâmetros de consulta:",
            bool(endereco.query)
        )

    print(
        "\nTotal de endpoints candidatos:",
        len(encontrados)
    )

    return encontrados


def main():

    print("=" * 65)

    print("REDE DE ACESSO")

    print("DIAGNÓSTICO SELENIUM — MCOM")

    print(
        "Data:",
        datetime.now().astimezone().isoformat(
            timespec="seconds"
        )
    )

    print("=" * 65)

    try:

        if not verificar_acesso():

            print(
                "Diagnóstico interrompido."
            )

            return

    except requests.RequestException as erro:

        print(
            "Falha na verificação de acesso:",
            erro
        )

        return


    opcoes = Options()

    opcoes.add_argument(
        "--start-maximized"
    )

    opcoes.add_argument(
        f"--user-agent={USER_AGENT}"
    )

    opcoes.set_capability(
        "goog:loggingPrefs",
        {
            "performance": "ALL"
        }
    )

    driver = None

    try:

        print("\nIniciando o Chrome...")

        driver = webdriver.Chrome(
            options=opcoes
        )

        driver.set_page_load_timeout(45)

        print(
            "Versão do navegador:",
            driver.capabilities.get(
                "browserVersion"
            )
        )

        print(
            "Acessando:",
            URL
        )

        driver.get(URL)

        try:

            WebDriverWait(
                driver,
                25
            ).until(
                lambda navegador: bool(
                    localizar_noticias(
                        navegador.page_source
                    )[1]
                )
            )

            print(
                "Links candidatos carregados."
            )

        except TimeoutException:

            print(
                "Nenhum link candidato identificado "
                "durante o período de espera."
            )


        html = driver.page_source

        soup, noticias = localizar_noticias(
            html
        )

        print("\n=== HTML RENDERIZADO ===")

        print(
            "Título da página:",
            driver.title
        )

        print(
            "URL final:",
            driver.current_url
        )

        print(
            "Tamanho do HTML:",
            len(html.encode("utf-8")),
            "bytes"
        )

        seletores = [
            "article",
            "article.entry",
            "span.summary",
            "p.description",
            ".listing",
            "h2",
            "h3",
            "main"
        ]

        for seletor in seletores:

            print(
                seletor,
                ":",
                len(soup.select(seletor))
            )

        print(
            "\nLinks candidatos de notícias:",
            len(noticias)
        )

        for numero, noticia in enumerate(
            list(noticias.values())[:5],
            start=1
        ):

            print(
                "\nExemplo:",
                numero
            )

            print(
                "Título:",
                noticia["titulo"]
            )

            print(
                "Link:",
                noticia["link"]
            )

            print(
                "Classes:",
                noticia["classes"]
            )

            print(
                "Estrutura HTML:"
            )

            for elemento in list(
                noticia["tag"].parents
            )[:4]:

                print(
                    elemento.name,
                    "| classes:",
                    elemento.get("class", [])
                )


        endpoints = investigar_requisicoes(
            driver
        )


        print("\n" + "=" * 65)

        print("CONCLUSÃO DO DIAGNÓSTICO")

        if noticias:

            print(
                "Foram encontrados links candidatos "
                "de notícias após a renderização "
                "pelo navegador."
            )

            print(
                "O resultado deve ser comparado "
                "com os diagnósticos anteriores."
            )

        else:

            print(
                "O Selenium não localizou notícias "
                "pelos critérios utilizados."
            )

        if endpoints:

            print(
                "Foram identificadas requisições "
                "candidatas à investigação de uma API."
            )

            print(
                "A disponibilidade pública e o conteúdo "
                "dos endpoints ainda precisam ser validados."
            )

        print(
            "\nNenhum arquivo CSV foi modificado."
        )

    except WebDriverException as erro:

        print(
            "Falha durante a execução do navegador:",
            erro
        )

    finally:

        if driver is not None:

            driver.quit()

            print(
                "Navegador encerrado."
            )


if __name__ == "__main__":

    main()
