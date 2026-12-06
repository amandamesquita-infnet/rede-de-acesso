
import requests

from config import API_URL


def consultar_municipio(codigo_ibge):

    resposta = requests.get(
        f"{API_URL}/municipios/{codigo_ibge}",
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()


def comparar_municipios(codigos_ibge):

    resposta = requests.post(
        f"{API_URL}/comparacao",
        json={
            "codigos_ibge": codigos_ibge
        },
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()


def verificar_status_api():

    resposta = requests.get(
        f"{API_URL}/",
        timeout=5
    )

    resposta.raise_for_status()

    return resposta.json()


def listar_municipios():

    resposta = requests.get(
        f"{API_URL}/municipios",
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()


def listar_noticias():

    resposta = requests.get(
        f"{API_URL}/noticias",
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()


def obter_detalhes_erro(resposta):

    """
    Extrai uma mensagem de erro da resposta da API
    sem depender de uma estrutura JSON obrigatória.
    """

    try:

        dados = resposta.json()

        if isinstance(dados, dict):

            return dados

    except ValueError:

        pass

    return {}


def processar_texto(texto):

    resposta = requests.post(
        f"{API_URL}/processar_texto",
        json={
            "texto": texto
        },
        timeout=30
    )

    # Entrada inválida
    if resposta.status_code == 422:

        dados = obter_detalhes_erro(resposta)

        detalhe = dados.get(
            "detail",
            "O texto enviado não atende aos critérios da análise."
        )

        if not isinstance(detalhe, str):

            detalhe = (
                "O texto enviado não atende "
                "aos critérios da análise."
            )

        erros = dados.get("erros", [])

        if isinstance(erros, list) and erros:

            primeiro_erro = erros[0]

            if isinstance(primeiro_erro, dict):

                detalhe = primeiro_erro.get(
                    "mensagem",
                    detalhe
                )

        raise ValueError(detalhe)


    # Modelo indisponível ou ocupado
    if resposta.status_code == 503:

        dados = obter_detalhes_erro(resposta)

        raise RuntimeError(
            dados.get(
                "detail",
                "O modelo está indisponível ou ocupado."
            )
        )


    # Timeout informado pelo servidor
    if resposta.status_code == 504:

        dados = obter_detalhes_erro(resposta)

        raise requests.exceptions.Timeout(
            dados.get(
                "detail",
                "A análise excedeu o tempo limite."
            ),
            response=resposta
        )


    # Erro interno do servidor
    if resposta.status_code == 500:

        dados = obter_detalhes_erro(resposta)

        raise RuntimeError(
            dados.get(
                "detail",
                "Ocorreu um erro interno durante a análise."
            )
        )

    resposta.raise_for_status()

    return resposta.json()
