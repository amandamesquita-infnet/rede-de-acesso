
import streamlit as st


st.title("🌐 Rede de Acesso")

st.caption(
    "Radar de Inclusão Digital e Conectividade "
    "nos Municípios Brasileiros"
)

st.markdown("---")


# Apresentação do problema
st.header("Problema de Negócio")

with st.container(border=True):

    st.write(
        """
        O acesso à internet ocorre de forma desigual
        entre os municípios brasileiros.

        As limitações de conectividade podem dificultar
        o acesso a serviços públicos digitais, recursos
        educacionais, informações e oportunidades
        profissionais.

        A análise conjunta de indicadores de acesso
        domiciliar à internet e renda permite identificar
        diferenças territoriais relevantes para o
        planejamento de políticas de inclusão digital.
        """
    )


st.info(
    "Quais municípios brasileiros apresentam maiores "
    "limitações de acesso digital e como essa condição "
    "se relaciona com indicadores de renda?"
)


st.markdown("---")


# Objetivos
st.header("Objetivo do Projeto")

st.write(
    """
    Desenvolver uma aplicação interativa de Ciência
    de Dados que integre indicadores socioeconômicos,
    informações textuais e recursos de inteligência
    artificial para apoiar a análise das desigualdades
    digitais entre os municípios brasileiros.
    """
)


col1, col2, col3 = st.columns(3)

col1.metric(
    "Municípios na base",
    "5.570"
)

col2.metric(
    "Indicadores principais",
    "2"
)

col3.metric(
    "Ano dos dados municipais",
    "2022"
)

st.caption(
    "Características da base municipal utilizada "
    "na versão final do projeto."
)


st.markdown("---")


# Apoio à decisão
st.header("Apoio à Tomada de Decisão")

with st.container(border=True):

    st.write(
        """
        A aplicação foi desenvolvida para apoiar
        gestores públicos, pesquisadores e analistas
        interessados em compreender diferenças
        territoriais de conectividade.
        """
    )

    st.markdown(
        """
        O painel permite:

        - Comparar indicadores entre municípios.
        - Identificar territórios com vulnerabilidades
          socioeconômicas e digitais simultâneas.
        - Selecionar municípios para diagnósticos
          complementares de conectividade.
        - Explorar temas presentes nas notícias
          institucionais do setor de comunicações.
        - Exportar informações para análises posteriores.
        - Consultar indicadores em linguagem natural
          por meio do Assistente ESG.
        """
    )


st.subheader("Priorização Territorial")

st.write(
    """
    Um município é considerado potencialmente
    prioritário quando apresenta percentual de
    domicílios sem internet superior à mediana
    do recorte analisado e renda mediana per capita
    inferior à mediana das rendas municipais
    desse mesmo recorte.
    """
)

st.caption(
    "A classificação é exploratória, relativa ao recorte "
    "e não constitui um critério oficial de distribuição "
    "de recursos públicos."
)


st.markdown("---")


# ESG
st.header("ESG e Agenda 2030")

st.write(
    """
    O projeto está relacionado principalmente à dimensão
    social do ESG, ao explorar desigualdades de acesso
    digital e condições socioeconômicas.

    Sua contribuição está no apoio informacional
    ao planejamento de ações, e não na execução ou
    mensuração direta dos impactos dessas políticas.
    """
)


col1, col2, col3 = st.columns(3)


with col1:

    with st.container(border=True):

        st.subheader("ODS 4")

        st.write(
            "**Educação de Qualidade**"
        )

        st.write(
            """
            Apoiar a identificação de territórios
            para investigação de barreiras de acesso
            a recursos educacionais digitais.
            """
        )


with col2:

    with st.container(border=True):

        st.subheader("ODS 9")

        st.write(
            "**Indústria, Inovação e Infraestrutura**"
        )

        st.write(
            """
            Subsidiar diagnósticos e planejamento
            de iniciativas relacionadas à
            infraestrutura de conectividade.
            """
        )


with col3:

    with st.container(border=True):

        st.subheader("ODS 10")

        st.write(
            "**Redução das Desigualdades**"
        )

        st.write(
            """
            Identificar municípios que apresentam
            simultaneamente indicadores relativamente
            desfavoráveis de renda e conectividade.
            """
        )


st.markdown("---")


# Funcionalidades da aplicação
st.header("Explore a Aplicação")

funcionalidades = [

    (
        "Análise Municipal",
        "Indicadores, comparações, gráfico de dispersão "
        "e identificação de municípios prioritários."
    ),

    (
        "Notícias e Conectividade",
        "Exploração da base histórica de notícias do "
        "Ministério das Comunicações, com nuvem "
        "de palavras e frequência de termos."
    ),

    (
        "Análise com Modelo Local",
        "Classificação temática zero-shot utilizando "
        "um modelo multilíngue executado localmente."
    ),

    (
        "Assistente ESG",
        "Interpretação de indicadores com inteligência "
        "artificial generativa e memória conversacional."
    ),

    (
        "Dados Complementares",
        "Upload, validação, integração e exportação "
        "de arquivos CSV."
    ),

    (
        "API",
        "Consulta aos serviços disponibilizados "
        "pela FastAPI."
    )

]


for titulo, descricao in funcionalidades:

    with st.container(border=True):

        st.subheader(titulo)

        st.write(descricao)


st.markdown("---")


# Fontes de dados
st.header("Fontes de Dados")


col1, col2 = st.columns(2)


with col1:

    with st.container(border=True):

        st.subheader("Dados Estruturados")

        st.markdown(
            """
            **IBGE — Censo Demográfico 2022**

            - [Tabela SIDRA 9936](https://sidra.ibge.gov.br/tabela/9936)
            - [Tabela SIDRA 10295](https://sidra.ibge.gov.br/tabela/10295)
            - Acesso domiciliar à internet.
            - Rendimento domiciliar mediano per capita.
            """
        )


with col2:

    with st.container(border=True):

        st.subheader("Dados Textuais")

        st.markdown(
            """
            **Ministério das Comunicações**

            - [Portal institucional](https://www.gov.br/mcom/)
            - Notícias coletadas por Web Scraping.
            - Títulos, datas, resumos e links.
            - Base histórica de outubro e novembro de 2026.
            """
        )


st.markdown("---")


# Transparência metodológica
st.header("Limitações e Uso Responsável")

st.markdown(
    """
    - Os indicadores municipais são referentes ao
      Censo Demográfico 2022, não a medições em tempo real.

    - As associações observadas possuem caráter
      descritivo e não demonstram causalidade.

    - A base de notícias representa um recorte
      histórico das publicações institucionais.

    - O modelo local sugere categorias temáticas,
      sem garantir a classificação correta.

    - As respostas do Assistente ESG devem ser
      verificadas antes de orientar decisões.

    - A priorização territorial é uma ferramenta
      de apoio e não substitui avaliações técnicas,
      dados complementares ou decisões humanas.
    """
)


st.markdown("---")


st.caption(
    "Rede de Acesso | Projeto de Bloco — "
    "Inteligência Artificial Aplicada"
)
