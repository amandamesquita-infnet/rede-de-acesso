
"""
Rede de Acesso — Análise de Notícias.

Fonte: Ministério das Comunicações.

Os dados são disponibilizados pela FastAPI do projeto.
A página não realiza coleta diretamente no portal externo.

A análise considera títulos e resumos das publicações.
"""

import re
import pandas as pd
import streamlit as st
import altair as alt
import matplotlib.pyplot as plt

from collections import Counter
from wordcloud import WordCloud

from src.cliente_api import listar_noticias


# =====================================================
# CONFIGURAÇÕES
# =====================================================

COLUNAS = [
    "titulo",
    "data",
    "resumo",
    "link"
]

MESES = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro"
}

STOPWORDS = set(
    """
    a ao aos aquela aquelas aquele aqueles aquilo
    as até com como contra da das de dela delas dele
    deles depois do dos durante e ela elas ele eles em
    entre era eram essa essas esse esses esta estas
    este estes eu foi foram há isso isto já lhe lhes
    mais mas me mesmo mesma meu meus minha minhas
    muita muitas muito muitos na nas nem no nos nós
    nossa nossas nosso nossos num numa o os ou para
    pela pelas pelo pelos por porque qual quais quando
    que quem se sem ser seu seus sua suas são sob
    sobre também tem têm ter toda todas todo todos
    um uma umas uns você vocês onde ainda assim
    sendo sido está estão estar será serão
    """.split()
)


# =====================================================
# AQUISIÇÃO PELA FASTAPI
# =====================================================

@st.cache_data(
    ttl=300,
    show_spinner=False
)
def carregar_noticias():

    resposta = listar_noticias()

    # Compatibilidade com respostas em lista
    # ou com o objeto retornado pela FastAPI.
    if isinstance(resposta, dict):

        registros = resposta.get("noticias")

    else:

        registros = resposta

    if registros is None:

        raise ValueError(
            "A API não retornou os registros esperados."
        )

    df = pd.DataFrame(registros)

    if df.empty:

        return pd.DataFrame(columns=COLUNAS)

    ausentes = [
        coluna
        for coluna in COLUNAS
        if coluna not in df.columns
    ]

    if ausentes:

        raise ValueError(
            "Colunas ausentes na resposta: "
            + ", ".join(ausentes)
        )

    df = df[COLUNAS].copy()

    for coluna in [
        "titulo",
        "resumo",
        "link"
    ]:

        df[coluna] = (
            df[coluna]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    df["data"] = pd.to_datetime(
        df["data"],
        format="%d/%m/%Y",
        errors="coerce"
    )

    return df


# =====================================================
# PROCESSAMENTO TEXTUAL
# =====================================================

def calcular_frequencias(df):

    textos = (
        df["titulo"].fillna("")
        + " "
        + df["resumo"].fillna("")
    )

    texto = " ".join(
        textos.tolist()
    ).lower()

    palavras = re.findall(
        r"[^\W\d_]+",
        texto,
        flags=re.UNICODE
    )

    palavras_filtradas = [
        palavra
        for palavra in palavras
        if len(palavra) >= 3
        and palavra not in STOPWORDS
    ]

    return Counter(
        palavras_filtradas
    )


def preparar_exportacao(df):

    resultado = df[COLUNAS].copy()

    resultado["data"] = (
        resultado["data"]
        .dt.strftime("%d/%m/%Y")
        .fillna("")
    )

    return resultado


# =====================================================
# APRESENTAÇÃO
# =====================================================

st.title("Notícias e Análise Textual")

st.markdown(
    """
    Explore publicações do Ministério das Comunicações
    relacionadas à conectividade, inclusão digital,
    infraestrutura, políticas públicas e outros temas
    do setor de comunicações.

    A análise textual utiliza os títulos e resumos
    das notícias disponibilizadas pela API do projeto.
    """
)

st.info(
    """
    A base textual foi ampliada durante a revisão do
    Projeto de Bloco. A nova aquisição utiliza a API
    REST identificada no portal do Ministério das
    Comunicações após investigação com Selenium.
    """
)


# =====================================================
# CARREGAMENTO DOS DADOS
# =====================================================

try:

    with st.spinner(
        "Consultando notícias pela FastAPI..."
    ):

        df = carregar_noticias()

except Exception:

    st.error(
        "Não foi possível carregar as notícias. "
        "Verifique se a FastAPI está em execução."
    )

    st.stop()


if df.empty:

    st.warning(
        "Nenhuma notícia foi disponibilizada pela API."
    )

    st.stop()


quantidade_total = len(df)

datas_invalidas = int(
    df["data"].isna().sum()
)

df = df.dropna(
    subset=["data"]
).copy()

if datas_invalidas:

    st.warning(
        f"{datas_invalidas} registro(s) sem data válida "
        "foram excluídos da análise temporal."
    )

if df.empty:

    st.warning(
        "Não existem registros com datas válidas."
    )

    st.stop()


data_minima = df["data"].min()

data_maxima = df["data"].max()

quantidade_meses = (
    df["data"]
    .dt.to_period("M")
    .nunique()
)


# =====================================================
# INDICADORES
# =====================================================

st.subheader("Cobertura da base textual")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Notícias disponíveis",
    f"{quantidade_total:,}".replace(",", ".")
)

col2.metric(
    "Meses representados",
    quantidade_meses
)

col3.metric(
    "Última publicação da base",
    data_maxima.strftime("%d/%m/%Y")
)

st.caption(
    "Período disponível: "
    f"{data_minima.strftime('%d/%m/%Y')} a "
    f"{data_maxima.strftime('%d/%m/%Y')}."
)

st.caption(
    "A base representa uma coleta delimitada no tempo. "
    "Não corresponde a um serviço de notícias em tempo real. "
    "O último mês pode apresentar cobertura parcial."
)


# =====================================================
# FILTROS
# =====================================================

st.divider()

st.subheader("Filtros de análise")

col_inicio, col_fim = st.columns(2)

with col_inicio:

    data_inicio = st.date_input(
        "Data inicial",
        value=data_minima.date(),
        min_value=data_minima.date(),
        max_value=data_maxima.date(),
        format="DD/MM/YYYY",
        key="noticias_data_inicio"
    )

with col_fim:

    data_fim = st.date_input(
        "Data final",
        value=data_maxima.date(),
        min_value=data_minima.date(),
        max_value=data_maxima.date(),
        format="DD/MM/YYYY",
        key="noticias_data_fim"
    )


busca = st.text_input(
    "Buscar nos títulos e resumos",
    placeholder="Ex.: internet, conectividade, escolas",
    key="noticias_busca"
).strip()


if data_inicio > data_fim:

    st.error(
        "A data inicial deve ser anterior ou igual "
        "à data final."
    )

    st.stop()


df_filtrado = df[
    df["data"].between(
        pd.Timestamp(data_inicio),
        pd.Timestamp(data_fim)
    )
].copy()


if busca:

    filtro_textual = (
        df_filtrado["titulo"].str.contains(
            busca,
            case=False,
            regex=False,
            na=False
        )
        |
        df_filtrado["resumo"].str.contains(
            busca,
            case=False,
            regex=False,
            na=False
        )
    )

    df_filtrado = df_filtrado[
        filtro_textual
    ].copy()


df_filtrado = df_filtrado.sort_values(
    "data",
    ascending=False
)


st.metric(
    "Notícias no recorte selecionado",
    len(df_filtrado)
)


if df_filtrado.empty:

    st.warning(
        "Nenhuma notícia corresponde aos filtros "
        "selecionados. Amplie o período ou altere "
        "o termo de busca."
    )

    st.stop()


# =====================================================
# DISTRIBUIÇÃO TEMPORAL
# =====================================================

st.divider()

st.subheader("Distribuição mensal das notícias")

df_mensal = (
    df_filtrado.assign(
        mes=df_filtrado["data"]
        .dt.to_period("M")
        .astype(str)
    )
    .groupby("mes")
    .size()
    .reset_index(name="quantidade")
    .sort_values("mes")
)


df_mensal["periodo"] = (
    df_mensal["mes"]
    .apply(
        lambda valor:
        f"{MESES[int(valor[5:7])]}/{valor[:4]}"
    )
)


ordem_meses = (
    df_mensal["periodo"]
    .tolist()
)


grafico_mensal = (
    alt.Chart(df_mensal)
    .mark_bar(
        color="#2878B5",
        cornerRadiusTopLeft=5,
        cornerRadiusTopRight=5
    )
    .encode(
        x=alt.X(
            "periodo:N",
            title="Mês",
            sort=ordem_meses,
            axis=alt.Axis(labelAngle=0)
        ),
        y=alt.Y(
            "quantidade:Q",
            title="Quantidade de notícias",
            axis=alt.Axis(
                tickMinStep=1
            )
        ),
        tooltip=[
            alt.Tooltip(
                "periodo:N",
                title="Período"
            ),
            alt.Tooltip(
                "quantidade:Q",
                title="Notícias"
            )
        ]
    )
    .properties(height=300)
)

st.altair_chart(
    grafico_mensal,
    use_container_width=True
)

st.caption(
    "A quantidade de notícias reflete o conteúdo "
    "recuperado no recorte selecionado. Não representa "
    "diretamente o volume de investimentos ou ações "
    "governamentais."
)


# =====================================================
# ANÁLISE TEXTUAL
# =====================================================

st.divider()

st.subheader("Análise exploratória dos textos")

st.markdown(
    """
    A análise identifica termos recorrentes nos títulos
    e resumos das notícias selecionadas.

    Foram removidas palavras funcionais da língua
    portuguesa e palavras com menos de três caracteres.
    """
)

frequencias = calcular_frequencias(
    df_filtrado
)


if not frequencias:

    st.warning(
        "Não foram encontrados termos suficientes "
        "para produzir a análise textual."
    )

else:

    col_nuvem, col_frequencia = st.columns(2)

    with col_nuvem:

        st.markdown("#### Nuvem de palavras")

        nuvem = WordCloud(
            width=900,
            height=550,
            background_color="white",
            colormap="viridis",
            max_words=100,
            random_state=11
        ).generate_from_frequencies(
            frequencias
        )

        fig, ax = plt.subplots(
            figsize=(10, 6)
        )

        ax.imshow(
            nuvem,
            interpolation="bilinear"
        )

        ax.axis("off")

        fig.tight_layout(pad=0)

        st.pyplot(fig)

        plt.close(fig)


    with col_frequencia:

        st.markdown(
            "#### Frequência de termos"
        )

        quantidade_termos = st.selectbox(
            "Quantidade de termos",
            options=[10, 15, 20, 30],
            index=0,
            key="noticias_quantidade_termos"
        )

        df_frequencia = pd.DataFrame(
            frequencias.most_common(
                quantidade_termos
            ),
            columns=[
                "termo",
                "frequencia"
            ]
        )

        grafico_frequencia = (
            alt.Chart(df_frequencia)
            .mark_bar(
                color="#2878B5",
                cornerRadiusEnd=4
            )
            .encode(
                x=alt.X(
                    "frequencia:Q",
                    title="Ocorrências"
                ),
                y=alt.Y(
                    "termo:N",
                    title=None,
                    sort="-x"
                ),
                tooltip=[
                    alt.Tooltip(
                        "termo:N",
                        title="Termo"
                    ),
                    alt.Tooltip(
                        "frequencia:Q",
                        title="Ocorrências"
                    )
                ]
            )
            .properties(
                height=max(
                    300,
                    quantidade_termos * 22
                )
            )
        )

        st.altair_chart(
            grafico_frequencia,
            use_container_width=True
        )


st.caption(
    "A frequência corresponde ao número de ocorrências "
    "dos termos, não à quantidade de documentos que "
    "contêm cada palavra. A análise não realiza "
    "lematização nem agrupamento semântico."
)


# =====================================================
# TABELA DE NOTÍCIAS
# =====================================================

st.divider()

st.subheader("Publicações selecionadas")

df_exibicao = preparar_exportacao(
    df_filtrado
)

st.dataframe(
    df_exibicao,
    hide_index=True,
    use_container_width=True,
    column_config={
        "titulo": st.column_config.TextColumn(
            "Título",
            width="large"
        ),
        "data": st.column_config.TextColumn(
            "Publicação",
            width="small"
        ),
        "resumo": st.column_config.TextColumn(
            "Resumo",
            width="large"
        ),
        "link": st.column_config.LinkColumn(
            "Fonte",
            display_text="Abrir notícia"
        )
    }
)


# =====================================================
# EXPORTAÇÃO
# =====================================================

st.subheader("Exportar resultados")

csv = df_exibicao.to_csv(
    index=False,
    sep=";"
).encode("utf-8-sig")


registros_txt = []

for registro in df_exibicao.to_dict(
    orient="records"
):

    registros_txt.append(
        f"Título: {registro['titulo']}\n"
        f"Data: {registro['data']}\n"
        f"Resumo: {registro['resumo']}\n"
        f"Fonte: {registro['link']}"
    )


texto_exportacao = (
    "\n\n" + "=" * 60 + "\n\n"
).join(registros_txt)


col_csv, col_txt = st.columns(2)

with col_csv:

    st.download_button(
        label="Baixar notícias em CSV",
        data=csv,
        file_name="noticias_mcom_filtradas.csv",
        mime="text/csv",
        use_container_width=True
    )

with col_txt:

    st.download_button(
        label="Baixar notícias em TXT",
        data=texto_exportacao.encode("utf-8"),
        file_name="noticias_mcom_filtradas.txt",
        mime="text/plain",
        use_container_width=True
    )


# =====================================================
# CONTEXTO E LIMITAÇÕES
# =====================================================

st.divider()

with st.expander(
    "Fonte, metodologia e limitações"
):

    st.markdown(
        """
        **Fonte:** Ministério das Comunicações (MCom).

        **Aquisição histórica:** Requests e BeautifulSoup.

        **Investigação da nova estrutura:** Selenium e
        análise das requisições HTTP do navegador.

        **Aquisição atual:** consulta direta à API REST
        identificada no portal institucional.

        **Tratamento:** validação de títulos, resumos,
        links e datas; seleção de registros do tipo
        News Item; verificação do recorte temporal
        e de duplicidades.

        **Integração:** a página utiliza a FastAPI do
        Rede de Acesso para consumir o arquivo de
        notícias previamente processado.

        A base reúne comunicações institucionais e
        não representa uma amostra de toda a cobertura
        jornalística brasileira.

        A frequência de termos não permite medir,
        isoladamente, a efetividade das políticas
        públicas ou o impacto das ações divulgadas.
        """
    )

    st.markdown(
        "[Acessar o portal do Ministério das Comunicações]"
        "(https://www.gov.br/mcom/pt-br)"
    )

    st.markdown(
        """
        A análise textual pode auxiliar a identificação
        de temas relevantes para investigação no contexto
        dos ODS 4, 9 e 10, complementando os indicadores
        municipais apresentados nas demais páginas.
        """
    )
