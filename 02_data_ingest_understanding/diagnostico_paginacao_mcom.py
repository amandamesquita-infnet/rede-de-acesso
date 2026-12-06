
"""
Rede de Acesso — Diagnóstico da paginação da API MCom.

Investiga os endereços retornados pelo campo batching.

Não modifica arquivos de dados.
"""

from urllib.parse import urlparse, urljoin

from coleta_noticias_mcom_api import (
    BASE_API,
    verificar_robots,
    obter_intervalo,
    consultar_api,
    sessao
)


def main():

    print("=" * 65)
    print("DIAGNÓSTICO DA PAGINAÇÃO — API MCOM")
    print("=" * 65)

    robots = verificar_robots()

    intervalo = obter_intervalo(robots)

    url = f"{BASE_API}/setembro"

    dados, url_consultada = consultar_api(
        url,
        robots,
        intervalo,
        parametros={
            "b_size": 25
        }
    )

    print("\nURL consultada:")
    print(url_consultada)

    print("\nTotal de itens:")
    print(dados["items_total"])

    print("\nItens recebidos:")
    print(len(dados["items"]))

    paginacao = dados.get("batching") or {}

    print("\n=== CAMPOS DE PAGINAÇÃO ===")

    for campo, valor in paginacao.items():

        print(f"{campo}: {valor}")

    proxima = paginacao.get("next")

    if not proxima:

        print("\nNão há próxima página.")

        return

    url_resolvida = urljoin(
        url_consultada,
        proxima
    )

    endereco = urlparse(
        url_resolvida
    )

    print("\n=== ANÁLISE DA PRÓXIMA PÁGINA ===")

    print("URL resolvida:", url_resolvida)
    print("Protocolo:", endereco.scheme)
    print("Domínio:", endereco.netloc)
    print("Caminho:", endereco.path)
    print("Parâmetros:", endereco.query)

    print("\nNenhum arquivo CSV foi modificado.")


if __name__ == "__main__":

    try:

        main()

    finally:

        sessao.close()
