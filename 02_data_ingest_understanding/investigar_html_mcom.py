
"""
Investigação da estrutura HTML do portal do MCom.

Identifica possíveis mudanças nos elementos HTML
utilizados na listagem de notícias.

Não modifica os arquivos CSV do projeto.
"""

import time
import requests

from collections import Counter
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser


URL = (
    "https://www.gov.br/mcom/pt-br/"
    "noticias/2026/novembro"
)

USER_AGENT = "RedeDeAcessoAcademico/1.0"

headers = {
    "User-Agent": USER_AGENT
}


# Consulta as orientações de acesso automatizado.
url_robots = "https://www.gov.br/robots.txt"

resposta_robots = requests.get(
    url_robots,
    headers=headers,
    timeout=30
)

resposta_robots.raise_for_status()

robots = RobotFileParser()

robots.set_url(url_robots)

robots.parse(
    resposta_robots.text.splitlines()
)

if not robots.can_fetch(USER_AGENT, URL):

    raise RuntimeError(
        "Acesso automatizado não permitido."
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

time.sleep(intervalo)


# Obtém o HTML sem executar JavaScript.
resposta = requests.get(
    URL,
    headers=headers,
    timeout=30,
    allow_redirects=False
)

if resposta.is_redirect:

    raise RuntimeError(
        "A página retornou um redirecionamento. "
        "É necessário verificar o endereço de destino."
    )

resposta.raise_for_status()


soup = BeautifulSoup(
    resposta.text,
    "html.parser"
)


print("=" * 65)

print("INVESTIGAÇÃO DO HTML — MCOM")

print("=" * 65)

print("Status HTTP:", resposta.status_code)

print("URL:", resposta.url)

print("Tamanho do HTML:", len(resposta.content))

print(
    "Título da página:",
    soup.title.get_text(strip=True)
    if soup.title
    else "Não encontrado"
)


# Investiga os seletores conhecidos.
seletores = [
    "article",
    "article.entry",
    "span.summary",
    "p.description",
    "h2",
    "h3",
    ".tileItem",
    ".tileHeadline",
    ".summary",
    ".listing",
    "#content",
    "#content-core",
    "main"
]


print("\n=== SELETORES HTML ===")

for seletor in seletores:

    print(
        seletor,
        ":",
        len(soup.select(seletor))
    )


# Procura links de notícias independentemente
# das classes CSS.
noticias = {}

prefixo = "/mcom/pt-br/noticias/2026/novembro/"


for tag in soup.select("a[href]"):

    link = urljoin(
        resposta.url,
        tag["href"]
    )

    endereco = urlparse(link)

    titulo = tag.get_text(
        " ",
        strip=True
    )

    if endereco.hostname != "www.gov.br":

        continue

    if not endereco.path.startswith(prefixo):

        continue

    caminho_noticia = endereco.path[
        len(prefixo):
    ].strip("/")

    if not caminho_noticia:

        continue

    if len(titulo) < 15:

        continue

    if link not in noticias:

        noticias[link] = tag


print("\n=== POSSÍVEIS LINKS DE NOTÍCIAS ===")

print(
    "Quantidade de links encontrados:",
    len(noticias)
)


# Examina os elementos que contêm os links.
for numero, (link, tag) in enumerate(
    list(noticias.items())[:5],
    start=1
):

    print("\n" + "-" * 65)

    print("Exemplo:", numero)

    print(
        "Título:",
        tag.get_text(" ", strip=True)
    )

    print("Link:", link)

    print(
        "Classes do link:",
        tag.get("class", [])
    )

    print("Estrutura dos elementos superiores:")

    for elemento in list(tag.parents)[:5]:

        print(
            "Tag:",
            elemento.name,
            "| ID:",
            elemento.get("id"),
            "| Classes:",
            elemento.get("class", [])
        )


# Identifica as classes mais frequentes.
classes = Counter()

for elemento in soup.find_all(class_=True):

    classes.update(
        elemento.get("class", [])
    )


print("\n=== CLASSES CSS MAIS FREQUENTES ===")

for classe, quantidade in classes.most_common(20):

    print(classe, ":", quantidade)


# Conclusão preliminar.
print("\n=== CONCLUSÃO ===")

if noticias:

    print(
        "Foram encontrados possíveis links de notícias "
        "diretamente no HTML recebido."
    )

    print(
        "É necessário validar os novos seletores "
        "antes de atualizar o coletor."
    )

else:

    print(
        "Não foram encontrados links de notícias "
        "pelos critérios utilizados."
    )

    print(
        "É necessária investigação complementar "
        "da estrutura da página."
    )


print("\nNenhum arquivo CSV foi modificado.")