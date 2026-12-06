
"""
Rede de Acesso — Validação da nova API do MCom.

Investiga as requisições identificadas pelo Selenium
e verifica a possibilidade de aquisição direta de JSON.

Não altera os arquivos CSV existentes.
"""

import json
import time
import requests

from datetime import datetime
from urllib.parse import urlparse, parse_qsl
from urllib.robotparser import RobotFileParser

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException

from diagnostico_selenium_mcom import (
    URL,
    USER_AGENT,
    localizar_noticias
)


PREFIXO_API = (
    "/mcom/++api++/pt-br/noticias/2026/novembro"
)


def obter_robots():

    resposta = requests.get(
        "https://www.gov.br/robots.txt",
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/plain"
        },
        timeout=30
    )

    resposta.raise_for_status()

    robots = RobotFileParser()

    robots.set_url(
        "https://www.gov.br/robots.txt"
    )

    robots.parse(
        resposta.text.splitlines()
    )

    return robots


def respeitar_intervalo(robots):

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


def examinar_json(dados):

    if not isinstance(dados, dict):

        print(
            "Tipo de resposta:",
            type(dados).__name__
        )

        return


    print(
        "Campos principais:",
        list(dados.keys())
    )

    print(
        "Total informado:",
        dados.get("items_total", "Não informado")
    )

    itens = dados.get("items", [])

    if not isinstance(itens, list):

        print(
            "O campo items não é uma lista."
        )

        return


    print(
        "Quantidade de itens:",
        len(itens)
    )

    paginacao = dados.get("batching", {})

    if isinstance(paginacao, dict):

        print(
            "Campos de paginação:",
            list(paginacao.keys())
        )

        print(
            "Possui próxima página:",
            bool(paginacao.get("next"))
        )


    for numero, item in enumerate(
        itens[:3],
        start=1
    ):

        if not isinstance(item, dict):

            continue

        print(f"\nRegistro {numero}:")

        print(
            "Campos:",
            list(item.keys())
        )

        for campo in [
            "title",
            "description",
            "@id",
            "@type",
            "effective",
            "created",
            "modified"
        ]:

            if campo in item:

                valor = str(item[campo])

                print(
                    f"{campo}: {valor[:500]}"
                )


def consulta_direta(url, metodo, robots):

    endereco = urlparse(url)

    parametros = parse_qsl(
        endereco.query,
        keep_blank_values=True
    )

    print(
        "Método HTTP:",
        metodo
    )

    print(
        "Parâmetros identificados:",
        [nome for nome, _ in parametros]
    )

    # Mostra apenas parâmetros públicos de paginação.
    for nome, valor in parametros:

        if nome in {
            "b_start",
            "b_size",
            "page",
            "limit",
            "offset",
            "sort_on",
            "sort_order"
        }:

            print(
                f"{nome}: {valor}"
            )


    if metodo != "GET":

        print(
            "Consulta não reproduzida: "
            "método diferente de GET."
        )

        return


    # Evita reproduzir parâmetros potencialmente sensíveis.
    palavras_sensiveis = [
        "token",
        "auth",
        "password",
        "secret",
        "session",
        "credential",
        "signature",
        "api_key",
        "apikey"
    ]

    for nome, _ in parametros:

        if any(
            palavra in nome.lower()
            for palavra in palavras_sensiveis
        ):

            print(
                "Consulta interrompida: "
                "parâmetro potencialmente sensível."
            )

            return


    if not robots.can_fetch(USER_AGENT, url):

        print(
            "Consulta direta não realizada: "
            "restrição indicada no robots.txt."
        )

        return


    respeitar_intervalo(robots)

    resposta = requests.get(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json"
        },
        timeout=30,
        allow_redirects=False
    )

    print(
        "Status da consulta direta:",
        resposta.status_code
    )

    print(
        "Content-Type:",
        resposta.headers.get("Content-Type")
    )

    if resposta.status_code != 200:

        print(
            "Consulta direta não validada."
        )

        return


    try:

        dados = resposta.json()

    except ValueError:

        print(
            "A resposta não contém JSON válido."
        )

        return


    print("\n=== JSON RECEBIDO DIRETAMENTE ===")

    examinar_json(dados)


def main():

    print("=" * 65)

    print("REDE DE ACESSO")

    print("VALIDAÇÃO DA NOVA API DO MCOM")

    print(
        "Data:",
        datetime.now().astimezone().isoformat(
            timespec="seconds"
        )
    )

    print("=" * 65)


    try:

        robots = obter_robots()

    except requests.RequestException as erro:

        print(
            "Não foi possível consultar robots.txt:",
            erro
        )

        return


    if not robots.can_fetch(USER_AGENT, URL):

        print(
            "Acesso automatizado não permitido."
        )

        return


    respeitar_intervalo(robots)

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

    driver = webdriver.Chrome(
        options=opcoes
    )

    try:

        driver.set_page_load_timeout(45)

        driver.execute_cdp_cmd(
            "Network.enable",
            {}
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

        except TimeoutException:

            print(
                "Tempo de espera pelos links excedido."
            )


        eventos = driver.get_log(
            "performance"
        )

        requisicoes = {}

        respostas = []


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


            metodo = mensagem.get(
                "method"
            )

            parametros = mensagem.get(
                "params",
                {}
            )

            request_id = parametros.get(
                "requestId"
            )


            if metodo == "Network.requestWillBeSent":

                requisicao = parametros.get(
                    "request",
                    {}
                )

                requisicoes[request_id] = (
                    requisicao.get("method")
                )


            elif metodo == "Network.responseReceived":

                resposta = parametros.get(
                    "response",
                    {}
                )

                url = resposta.get(
                    "url",
                    ""
                )

                endereco = urlparse(url)

                if endereco.hostname != "www.gov.br":

                    continue

                if endereco.path not in {
                    PREFIXO_API,
                    PREFIXO_API + "/@querystring-search"
                }:

                    continue

                respostas.append(
                    {
                        "id": request_id,
                        "url": url,
                        "status": resposta.get("status"),
                        "mime": resposta.get("mimeType")
                    }
                )


        print(
            "\nRespostas candidatas:",
            len(respostas)
        )

        urls_verificadas = set()


        for resposta in respostas:

            url = resposta["url"]

            if url in urls_verificadas:

                continue

            urls_verificadas.add(url)

            endereco = urlparse(url)

            print("\n" + "=" * 65)

            print(
                "Endpoint:",
                endereco.path
            )

            print(
                "Status no navegador:",
                resposta["status"]
            )

            print(
                "Formato:",
                resposta["mime"]
            )


            # Examina o JSON recebido pelo navegador.
            try:

                corpo = driver.execute_cdp_cmd(
                    "Network.getResponseBody",
                    {
                        "requestId": resposta["id"]
                    }
                )

                if not corpo.get("base64Encoded"):

                    dados = json.loads(
                        corpo["body"]
                    )

                    print(
                        "\n=== JSON RECEBIDO PELO NAVEGADOR ==="
                    )

                    examinar_json(dados)

            except Exception as erro:

                print(
                    "Não foi possível examinar o corpo:",
                    type(erro).__name__
                )


            # Verifica a consulta independente do Selenium.
            print(
                "\n=== TESTE COM REQUESTS ==="
            )

            try:

                consulta_direta(
                    url,
                    requisicoes.get(resposta["id"]),
                    robots
                )

            except requests.RequestException as erro:

                print(
                    "Falha na consulta direta:",
                    type(erro).__name__
                )


    finally:

        driver.quit()

        print("\nNavegador encerrado.")


    print(
        "\nNenhum arquivo CSV foi modificado."
    )


if __name__ == "__main__":

    main()
