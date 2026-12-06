import streamlit as st
import pandas as pd
import requests
import altair as alt

from src.cliente_api import listar_municipios
from src.analise_indicadores import analisar_prioridades


st.title("Análise Municipal")

st.write(
    """
    Explore os indicadores de acesso à internet e renda dos municípios
    brasileiros. Utilize os filtros para selecionar uma unidade da federação
    e um município.
    """
)


# Consulta os dados pela FastAPI
try:
    dados_api = listar_municipios()

except requests.exceptions.RequestException:
    st.error(
        "Não foi possível conectar à API. "
        "Verifique se a FastAPI está em execução."
    )
    st.stop()


df_acesso = pd.DataFrame(
    dados_api["municipios"]
)


# Separa UF e nome do município
df_acesso["uf"] = df_acesso["municipio"].str.extract(
    r" - ([A-Z]{2})$"
)

df_acesso["municipio_nome"] = df_acesso["municipio"].str.replace(
    r" - [A-Z]{2}$",
    "",
    regex=True
)


# Integra dados complementares caso tenham sido enviados
if "dados_upload" in st.session_state:

    df_acesso = df_acesso.merge(
        st.session_state["dados_upload"],
        on="codigo_ibge",
        how="left"
    )


# Filtros
st.sidebar.markdown("---")
st.sidebar.subheader("Filtros da Análise")


ufs = sorted(
    df_acesso["uf"]
    .dropna()
    .unique()
)


if (
    "uf_selecionada" not in st.session_state
    or st.session_state["uf_selecionada"] not in ufs
):
    st.session_state["uf_selecionada"] = ufs[0]


uf_selecionada = st.sidebar.selectbox(
    "Selecione uma UF",
    ufs,
    key="uf_selecionada"
)


df_uf = df_acesso[
    df_acesso["uf"] == uf_selecionada
].copy()


municipios = sorted(
    df_uf["municipio_nome"]
    .dropna()
    .unique()
)


if (
    "municipio_selecionado" not in st.session_state
    or st.session_state["municipio_selecionado"] not in municipios
):
    st.session_state["municipio_selecionado"] = municipios[0]


municipio_selecionado = st.sidebar.selectbox(
    "Selecione um município",
    municipios,
    key="municipio_selecionado"
)


# Município selecionado
dados_municipio = df_uf[
    df_uf["municipio_nome"] == municipio_selecionado
].iloc[0]


st.subheader(
    f"{municipio_selecionado} - {uf_selecionada}"
)


# Comparações com a UF
media_sem_internet_uf = (
    df_uf["percentual_sem_internet"].mean()
)


mediana_renda_uf = (
    df_uf["renda_mediana_per_capita"].median()
)


col1, col2, col3, col4 = st.columns(4)


with col1:
    st.metric(
        "Domicílios sem internet",
        f"{dados_municipio['percentual_sem_internet']:.2f}%"
    )


with col2:
    st.metric(
        f"Média em {uf_selecionada}",
        f"{media_sem_internet_uf:.2f}%"
    )


with col3:
    st.metric(
        "Renda mediana per capita",
        f"R$ {dados_municipio['renda_mediana_per_capita']:.2f}"
    )


with col4:
    st.metric(
        f"Mediana em {uf_selecionada}",
        f"R$ {mediana_renda_uf:.2f}"
    )


st.markdown("---")


# Municípios da UF


# Análise exploratória de renda e exclusão digital
st.subheader("Renda e Exclusão Digital")

st.write(
    """
    Compare os indicadores municipais de renda e acesso à
    internet para identificar territórios potencialmente
    prioritários para ações de inclusão digital.
    """
)

st.caption(
    "Fonte: IBGE — Censo Demográfico 2022. "
    "Cada ponto representa um município."
)

# Permite analisar a UF selecionada ou o Brasil.
abrangencia = st.radio(
    "Abrangência da análise",
    ["UF selecionada", "Brasil"],
    horizontal=True,
    key="abrangencia_dispersao"
)

if abrangencia == "Brasil":
    df_recorte = df_acesso.copy()
    nome_recorte = "Brasil"
else:
    df_recorte = df_uf.copy()
    nome_recorte = uf_selecionada

# Utiliza exclusivamente os indicadores oficiais.
colunas_analise = [
    "codigo_ibge",
    "municipio",
    "percentual_sem_internet",
    "renda_mediana_per_capita"
]

try:
    df_analise, mediana_internet, mediana_renda = (
        analisar_prioridades(
            df_recorte[colunas_analise]
        )
    )

except ValueError as erro:
    st.error(str(erro))
    df_analise = pd.DataFrame()

if df_analise.empty:

    st.warning(
        "Não existem dados válidos para apresentar "
        "a análise neste recorte."
    )

else:

    # Seleciona os municípios classificados como prioritários.
    df_prioritarios = df_analise[
        df_analise["prioridade"] == "Prioridade potencial"
    ].copy()

    total_municipios = len(df_analise)
    total_prioritarios = len(df_prioritarios)

    percentual_prioritarios = (
        total_prioritarios / total_municipios * 100
    )

    col_a, col_b, col_c = st.columns(3)

    col_a.metric(
        "Municípios analisados",
        f"{total_municipios:,}".replace(",", ".")
    )

    col_b.metric(
        "Prioridade potencial",
        f"{total_prioritarios:,}".replace(",", ".")
    )

    col_c.metric(
        "Proporção de municípios prioritários",
        f"{percentual_prioritarios:.2f}%"
    )

    # Exibe eventuais exclusões por inconsistência.
    total_excluidos = len(df_recorte) - total_municipios

    if total_excluidos > 0:
        st.warning(
            f"{total_excluidos} registros foram excluídos "
            "por indicadores inválidos ou ausentes."
        )

    # Identifica o município selecionado no filtro lateral.
    codigo_selecionado = dados_municipio["codigo_ibge"]

    df_analise["selecionado"] = (
        df_analise["codigo_ibge"] == codigo_selecionado
    )

    # O gráfico utiliza até 5.570 registros.
    # A configuração permite apresentar todos os municípios.
    alt.data_transformers.disable_max_rows()

    base = alt.Chart(df_analise)

    pontos = base.mark_circle(
        size=65,
        opacity=0.70
    ).encode(

        x=alt.X(
            "renda_mediana_per_capita:Q",
            title="Renda mediana per capita (R$)",
            scale=alt.Scale(zero=False)
        ),

        y=alt.Y(
            "percentual_sem_internet:Q",
            title="Domicílios sem internet (%)",
            scale=alt.Scale(zero=True)
        ),

        color=alt.Color(
            "prioridade:N",
            title="Classificação exploratória",
            scale=alt.Scale(
                domain=[
                    "Prioridade potencial",
                    "Demais municípios"
                ],
                range=[
                    "#E58B47",
                    "#4C9BE8"
                ]
            )
        ),

        tooltip=[
            alt.Tooltip(
                "municipio:N",
                title="Município"
            ),
            alt.Tooltip(
                "codigo_ibge:N",
                title="Código IBGE"
            ),
            alt.Tooltip(
                "percentual_sem_internet:Q",
                title="Sem internet (%)",
                format=".2f"
            ),
            alt.Tooltip(
                "renda_mediana_per_capita:Q",
                title="Renda per capita (R$)",
                format=".2f"
            ),
            alt.Tooltip(
                "prioridade:N",
                title="Classificação"
            )
        ]
    )

    # Linha vertical: mediana da renda.
    linha_renda = alt.Chart(
        pd.DataFrame({
            "referencia_renda": [mediana_renda]
        })
    ).mark_rule(
        color="#999999",
        strokeDash=[6, 4],
        strokeWidth=1.5
    ).encode(
        x="referencia_renda:Q"
    )

    # Linha horizontal: mediana da exclusão digital.
    linha_internet = alt.Chart(
        pd.DataFrame({
            "referencia_internet": [mediana_internet]
        })
    ).mark_rule(
        color="#999999",
        strokeDash=[6, 4],
        strokeWidth=1.5
    ).encode(
        y="referencia_internet:Q"
    )

    # Destaca o município selecionado.
    destaque = base.transform_filter(
        alt.datum.selecionado == True
    ).mark_circle(
        size=240,
        filled=False,
        stroke="#F2CC60",
        strokeWidth=3
    ).encode(
        x="renda_mediana_per_capita:Q",
        y="percentual_sem_internet:Q"
    )

    grafico = (
        linha_renda
        + linha_internet
        + pontos
        + destaque
    ).properties(
        title=f"Renda e exclusão digital — {nome_recorte}",
        height=450
    ).interactive()

    st.altair_chart(
        grafico,
        width="stretch"
    )

    st.caption(
        f"Linhas de referência: mediana municipal de "
        f"domicílios sem internet = {mediana_internet:.3f}% "
        f"e mediana das rendas medianas municipais = "
        f"R$ {mediana_renda:.2f}. "
        "O círculo amarelo destaca o município selecionado."
    )

    # Explicação do critério de priorização.
    with st.expander("Como interpretar o gráfico?"):

        st.markdown(
            """
            O gráfico permite identificar diferenças
            socioeconômicas e de conectividade entre municípios.

            - **Quadrante superior esquerdo:** maior exclusão
              digital e menor renda em relação às medianas
              do recorte. Representa a prioridade potencial.

            - **Quadrante superior direito:** maior exclusão
              digital, apesar da renda relativamente maior.

            - **Quadrante inferior esquerdo:** menor renda
              e menor exclusão digital relativa.

            - **Quadrante inferior direito:** maior renda
              e menor exclusão digital relativa.

            Municípios com valores exatamente iguais às
            medianas não são classificados como prioritários.

            A metodologia é exploratória e não demonstra
            causalidade entre renda e acesso à internet.
            """
        )

    # Tabela dos municípios potencialmente prioritários.
    st.subheader("Municípios Potencialmente Prioritários")

    st.write(
        """
        Municípios que apresentam simultaneamente renda
        inferior à mediana e percentual de domicílios sem
        internet superior à mediana do recorte selecionado.
        """
    )

    if df_prioritarios.empty:

        st.info(
            "Nenhum município atende simultaneamente "
            "aos dois critérios neste recorte."
        )

    else:

        df_prioritarios_exibicao = (
            df_prioritarios[colunas_analise]
            .sort_values(
                by=[
                    "percentual_sem_internet",
                    "renda_mediana_per_capita"
                ],
                ascending=[False, True]
            )
            .rename(
                columns={
                    "codigo_ibge": "Código IBGE",
                    "municipio": "Município",
                    "percentual_sem_internet":
                        "Domicílios sem internet (%)",
                    "renda_mediana_per_capita":
                        "Renda mediana per capita (R$)"
                }
            )
        )

        st.dataframe(
            df_prioritarios_exibicao,
            width="stretch",
            hide_index=True,
            column_config={
                "Código IBGE":
                    st.column_config.TextColumn(
                        "Código IBGE"
                    ),
                "Domicílios sem internet (%)":
                    st.column_config.NumberColumn(
                        "Domicílios sem internet (%)",
                        format="%.2f%%"
                    ),
                "Renda mediana per capita (R$)":
                    st.column_config.NumberColumn(
                        "Renda mediana per capita (R$)",
                        format="R$ %.2f"
                    )
            }
        )

        st.download_button(
            label="Baixar municípios prioritários (CSV)",
            data=df_prioritarios_exibicao.to_csv(
                index=False,
                sep=";",
                decimal=","
            ).encode("utf-8-sig"),
            file_name=(
                f"municipios_prioritarios_{nome_recorte}.csv"
            ),
            mime="text/csv"
        )

    st.info(
        "A priorização pode subsidiar a seleção inicial "
        "de territórios para diagnósticos de conectividade, "
        "planejamento de infraestrutura e ações de inclusão "
        "digital, contribuindo para os ODS 4, 9 e 10."
    )

    st.caption(
        "A classificação é relativa ao recorte selecionado "
        "e não constitui um critério oficial de distribuição "
        "de recursos. Decisões definitivas exigem dados "
        "complementares e avaliação humana."
    )

st.markdown("---")



st.subheader(
    f"Municípios de {uf_selecionada}"
)


df_uf_exibicao = (
    df_uf[
        [
            "codigo_ibge",
            "municipio_nome",
            "percentual_sem_internet",
            "renda_mediana_per_capita"
        ]
    ]
    .sort_values(
        by="percentual_sem_internet",
        ascending=False
    )
    .rename(
        columns={
            "codigo_ibge": "Código IBGE",
            "municipio_nome": "Município",
            "percentual_sem_internet": "Domicílios sem internet (%)",
            "renda_mediana_per_capita": "Renda mediana per capita (R$)"
        }
    )
)


st.dataframe(
    df_uf_exibicao,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Código IBGE": st.column_config.TextColumn(
            "Código IBGE"
        ),
        "Município": st.column_config.TextColumn(
            "Município"
        ),
        "Domicílios sem internet (%)": st.column_config.NumberColumn(
            "Domicílios sem internet (%)",
            format="%.2f%%"
        ),
        "Renda mediana per capita (R$)": st.column_config.NumberColumn(
            "Renda mediana per capita (R$)",
            format="R$ %.2f"
        )
    }
)


st.markdown("---")


# Panorama nacional
st.subheader("Panorama Nacional")


st.write(
    """
    Municípios com os maiores percentuais de domicílios
    sem conexão domiciliar à internet.
    """
)


df_nacional = (
    df_acesso[
        [
            "codigo_ibge",
            "municipio",
            "percentual_sem_internet",
            "renda_mediana_per_capita"
        ]
    ]
    .sort_values(
        by="percentual_sem_internet",
        ascending=False
    )
    .head(10)
    .rename(
        columns={
            "codigo_ibge": "Código IBGE",
            "municipio": "Município",
            "percentual_sem_internet": "Domicílios sem internet (%)",
            "renda_mediana_per_capita": "Renda mediana per capita (R$)"
        }
    )
)


st.dataframe(
    df_nacional,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Domicílios sem internet (%)": st.column_config.NumberColumn(
            "Domicílios sem internet (%)",
            format="%.2f%%"
        ),
        "Renda mediana per capita (R$)": st.column_config.NumberColumn(
            "Renda mediana per capita (R$)",
            format="R$ %.2f"
        )
    }
)