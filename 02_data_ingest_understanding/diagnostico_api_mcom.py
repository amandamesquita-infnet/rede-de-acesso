
"""
Diagnóstico de disponibilidade da API REST do MCom.

Projeto Rede de Acesso.

Investiga uma alternativa de aquisição de dados
após a atualização do portal institucional.

Não altera a base de notícias existente.
"""

import time
import requests

from datetime import datetime
from urllib.robotparser import RobotFileParser


BASE_URL = (
    "https://www.gov.br/mcom/pt-br/"
    "noticias/2026/novembro"
)

USER_AGENT = "RedeDeAcessoAcademico/1.0"

sessao = requests.Session()

sessao.headers.update(
    {
        "User-Agent": USER_AGENT,
        "Accept": "application/json"
    }
)


print("=" * 65)

print("REDE DE ACESSO")

print("DIAGNÓSTICO DA API REST DO MCOM")

print(
    "Data:",
    datetime.now().astimezone().isoformat(
        timespec="seconds"
    )
)

print("=" * 65)


# Verifica as condições de acesso automatizado.
url_robots = "https://www.gov.br/robots.txt"

resposta_robots = sessao.get(
    url_robots,
    timeout=30
)

resposta_robots.raise_for_status()

robots = RobotFileParser()

robots.set_url(url_robots)

robots.parse(
    resposta_robots.text.splitlines()
)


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


# Endereços candidatos.
# A disponibilidade precisa ser verificada.
enderecos = [
    BASE_URL,
    BASE_URL + "/@search",
    BASE_URL.replace(
        "https://www.gov.br/",
        "https://www.gov.br/++api++/"
    ) + "/@search"
]


encontrou_api = False


for url in enderecos:

    print("\n" + "-" * 65)

    print("Testando:", url)

    if not robots.can_fetch(USER_AGENT, url):

        print(
            "Consulta não permitida pelo robots.txt."
        )

        continue


    time.sleep(intervalo)


    try:

        parametros = {}

        if url.endswith("/@search"):

            parametros = {
                "portal_type": "News Item",
                "b_size": 5,
                "metadata_fields": "effective"
            }


        resposta = sessao.get(
            url,
            params=parametros,
            timeout=30,
            allow_redirects=False
        )


        print(
            "Status HTTP:",
            resposta.status_code
        )

        print(
            "Content-Type:",
            resposta.headers.get("Content-Type")
        )


        if resposta.status_code in (401, 403, 429):

            print(
                "Acesso restrito ou limitado. "
                "Nenhuma tentativa de contornar a restrição."
            )

            break


        if resposta.is_redirect:

            print(
                "Redirecionamento recebido."
            )

            continue


        if resposta.status_code != 200:

            continue


        try:

            dados = resposta.json()

        except ValueError:

            print(
                "A resposta não contém JSON válido."
            )

            continue


        if not isinstance(dados, dict):

            print(
                "Estrutura JSON diferente da esperada."
            )

            continue


        print(
            "Campos disponíveis:",
            list(dados.keys())
        )


        itens = dados.get("items", [])


        print(
            "Total informado pela API:",
            dados.get("items_total")
        )

        print(
            "Itens recebidos:",
            len(itens)
        )


        for item in itens[:3]:

            if not isinstance(item, dict):

                continue

            print("\nExemplo de registro:")

            print(
                "Título:",
                item.get("title")
            )

            print(
                "Link:",
                item.get("@id")
            )

            print(
                "Tipo:",
                item.get("@type")
            )

            print(
                "Data efetiva:",
                item.get("effective")
            )

            print(
                "Campos:",
                list(item.keys())
            )


        if itens:

            encontrou_api = True

            print(
                "\nEndpoint candidato encontrado."
            )

            break


    except requests.RequestException as erro:

        print(
            "Falha na consulta:",
            erro
        )


print("\n" + "=" * 65)

print("CONCLUSÃO")


if encontrou_api:

    print(
        "Foi localizada uma resposta JSON com registros."
    )

    print(
        "A estrutura precisa ser validada antes "
        "de atualizar o processo de coleta."
    )

else:

    print(
        "Não foi encontrada uma API pública funcional "
        "pelos endereços testados."
    )


print(
    "\nNenhum arquivo CSV foi modificado."
)
