
import io

import pandas as pd
import requests
import streamlit as st

from src.cliente_api import listar_municipios


# Cache exclusivo dos dados públicos.
@st.cache_data(ttl=300, show_spinner=False)
def carregar_municipios():
    return listar_municipios()


st.title("Dados Complementares")

st.write(
    """
    Envie um arquivo CSV com informações adicionais
    sobre os municípios brasileiros.

    Os dados serão associados à base oficial por meio
    da coluna codigo_ibge, sem modificar permanentemente
    os arquivos originais do projeto.
    """
)


# Consulta da base oficial pela FastAPI
try:

    dados_api = carregar_municipios()

    df_acesso = pd.DataFrame(
        dados_api["municipios"]
    )

except (
    requests.exceptions.RequestException,
    KeyError,
    TypeError,
    ValueError
):

    st.error(
        "Não foi possível obter os dados da FastAPI."
    )

    st.stop()


if df_acesso.empty:

    st.warning(
        "A base municipal está vazia."
    )

    st.stop()


df_acesso["codigo_ibge"] = (
    df_acesso["codigo_ibge"].astype(str)
)


if df_acesso["codigo_ibge"].duplicated().any():

    st.error(
        "A base oficial apresenta códigos IBGE duplicados."
    )

    st.stop()


codigos_validos = set(
    df_acesso["codigo_ibge"]
)


# Protege os indicadores oficiais e campos auxiliares.
colunas_reservadas = set(
    df_acesso.columns
) | {
    "uf",
    "municipio_nome",
    "prioridade",
    "selecionado"
}

colunas_reservadas.discard("codigo_ibge")


# Orientações de utilização
with st.expander(
    "Requisitos do arquivo CSV",
    expanded=True
):

    st.markdown(
        """
        - O arquivo deve possuir a coluna `codigo_ibge`.
        - Cada código deve conter sete dígitos.
        - Deve existir apenas um registro por município.
        - Os códigos devem existir na base oficial.
        - O arquivo deve possuir pelo menos uma coluna adicional.
        - As colunas oficiais não podem ser sobrescritas.
        - São aceitos arquivos UTF-8 separados por vírgula
          ou ponto e vírgula.
        - Não envie dados pessoais ou informações sensíveis.

        Os dados enviados permanecem associados à sessão
        do usuário e não são enviados ao Assistente ESG.
        """
    )


# Modelo de arquivo para facilitar o upload
df_modelo = df_acesso[
    ["codigo_ibge"]
].head(5).copy()

df_modelo["indicador_complementar"] = ""


st.download_button(
    label="Baixar modelo de arquivo CSV",
    data=df_modelo.to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name="modelo_dados_complementares.csv",
    mime="text/csv"
)


st.markdown("---")


# Função de validação
def validar_upload(df):

    df = df.copy()

    df.columns = [
        str(coluna).strip()
        for coluna in df.columns
    ]

    if df.columns.duplicated().any():

        raise ValueError(
            "Existem nomes de colunas duplicados."
        )

    if df.empty:

        raise ValueError(
            "O arquivo enviado está vazio."
        )

    if "codigo_ibge" not in df.columns:

        raise ValueError(
            "O arquivo deve conter a coluna codigo_ibge."
        )

    if len(df.columns) < 2:

        raise ValueError(
            "Inclua pelo menos uma coluna adicional."
        )

    conflitos = (
        set(df.columns) & colunas_reservadas
    )

    if conflitos:

        raise ValueError(
            "O arquivo contém colunas reservadas: "
            + ", ".join(sorted(conflitos))
        )

    df["codigo_ibge"] = (
        df["codigo_ibge"]
        .astype("string")
        .str.strip()
    )

    formato_valido = (
        df["codigo_ibge"]
        .str.fullmatch(r"\d{7}")
        .fillna(False)
    )

    if not formato_valido.all():

        raise ValueError(
            "Existem códigos IBGE ausentes ou inválidos. "
            "Cada código deve possuir sete dígitos."
        )

    if df["codigo_ibge"].duplicated().any():

        raise ValueError(
            "Existem códigos IBGE duplicados. "
            "Mantenha apenas um registro por município."
        )

    desconhecidos = set(
        df["codigo_ibge"]
    ) - codigos_validos

    if desconhecidos:

        exemplos = ", ".join(
            sorted(desconhecidos)[:5]
        )

        raise ValueError(
            f"Foram encontrados {len(desconhecidos)} "
            f"códigos inexistentes na base oficial. "
            f"Exemplos: {exemplos}."
        )

    return df


# Controle do componente de upload
if "versao_upload" not in st.session_state:

    st.session_state["versao_upload"] = 0


if st.button(
    "Remover dados complementares da sessão"
):

    st.session_state.pop(
        "dados_upload",
        None
    )

    st.session_state["versao_upload"] += 1

    st.rerun()


st.subheader("Upload de arquivo CSV")


arquivo_upload = st.file_uploader(
    "Selecione um arquivo CSV",
    type=["csv"],
    key=(
        "arquivo_complementar_"
        + str(st.session_state["versao_upload"])
    )
)


if arquivo_upload is not None:

    if st.button(
        "Validar e integrar arquivo",
        type="primary"
    ):

        try:

            conteudo = arquivo_upload.getvalue()

            # Identifica o separador automaticamente.
            df_upload = pd.read_csv(
                io.BytesIO(conteudo),
                sep=None,
                engine="python",
                encoding="utf-8-sig",
                dtype=str
            )

            df_upload = validar_upload(
                df_upload
            )

            st.session_state["dados_upload"] = (
                df_upload
            )

            st.success(
                f"Arquivo validado com sucesso: "
                f"{len(df_upload)} registros."
            )

        except (
            ValueError,
            UnicodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError
        ) as erro:

            st.error(
                f"Não foi possível integrar o arquivo: {erro}"
            )

            if "dados_upload" in st.session_state:

                st.info(
                    "O último arquivo validado permanece ativo."
                )


# Integração com os dados mantidos na sessão
if "dados_upload" in st.session_state:

    try:

        df_upload = validar_upload(
            st.session_state["dados_upload"]
        )

        df_integrado = df_acesso.merge(
            df_upload,
            on="codigo_ibge",
            how="left",
            validate="one_to_one"
        )

    except ValueError as erro:

        st.session_state.pop(
            "dados_upload",
            None
        )

        st.error(
            f"Dados complementares removidos: {erro}"
        )

        st.stop()


    st.markdown("---")

    st.subheader("Cobertura dos dados complementares")

    total_base = len(df_acesso)

    total_upload = len(df_upload)

    cobertura = (
        total_upload / total_base * 100
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Municípios da base oficial",
        total_base
    )

    col2.metric(
        "Municípios com dados enviados",
        total_upload
    )

    col3.metric(
        "Cobertura municipal",
        f"{cobertura:.2f}%"
    )

    st.caption(
        "A cobertura representa os municípios presentes "
        "no arquivo enviado, não a completude de todas "
        "as variáveis complementares."
    )


    st.subheader("Dados enviados")

    st.dataframe(
        df_upload,
        width="stretch",
        hide_index=True
    )


    st.subheader("Dados integrados")

    st.success(
        f"A integração preservou os "
        f"{len(df_integrado)} municípios da base oficial."
    )

    st.dataframe(
        df_integrado.head(20),
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Amostra dos primeiros 20 registros integrados."
    )


    # Identificação da UF
    df_integrado["uf"] = (
        df_integrado["municipio"]
        .str.extract(r" - ([A-Z]{2})$")
    )

    ufs = sorted(
        df_integrado["uf"]
        .dropna()
        .unique()
    )


    st.subheader("Exportação dos dados")

    abrangencia = st.selectbox(
        "Selecione a abrangência para download",
        ["Brasil"] + ufs
    )

    if abrangencia == "Brasil":

        df_download = df_integrado.copy()

    else:

        df_download = df_integrado[
            df_integrado["uf"] == abrangencia
        ].copy()


    st.download_button(
        label="Baixar dados integrados em CSV",
        data=df_download.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name=(
            f"dados_integrados_{abrangencia}.csv"
        ),
        mime="text/csv"
    )

else:

    st.info(
        "Nenhum arquivo complementar está ativo na sessão."
    )
