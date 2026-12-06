
"""
Funções de análise exploratória dos indicadores municipais.

Projeto Rede de Acesso
"""

import numpy as np
import pandas as pd


def analisar_prioridades(df):
    """
    Identifica municípios potencialmente prioritários para
    ações de inclusão digital.

    Os critérios são relativos às medianas dos municípios
    do recorte analisado.

    A classificação é exploratória e não estabelece
    relações de causalidade.
    """

    dados = df.copy()

    coluna_internet = "percentual_sem_internet"
    coluna_renda = "renda_mediana_per_capita"

    # Converte os indicadores para valores numéricos.
    for coluna in [coluna_internet, coluna_renda]:
        dados[coluna] = pd.to_numeric(
            dados[coluna],
            errors="coerce"
        )

    # Mantém apenas pares de indicadores válidos.
    dados = dados.replace(
        [np.inf, -np.inf],
        np.nan
    )

    dados = dados.dropna(
        subset=[coluna_internet, coluna_renda]
    )

    dados = dados[
        dados[coluna_internet].between(0, 100)
        & (dados[coluna_renda] >= 0)
    ].copy()

    # Impede que registros duplicados influenciem as medianas.
    if dados["codigo_ibge"].duplicated().any():
        raise ValueError(
            "Foram encontrados códigos IBGE duplicados "
            "no recorte analisado."
        )

    # Não calcula referências quando não existem dados válidos.
    if dados.empty:
        dados["prioridade"] = pd.Series(dtype="str")
        return dados, None, None

    # Calcula as medianas municipais do recorte.
    mediana_internet = float(
        dados[coluna_internet].median()
    )

    mediana_renda = float(
        dados[coluna_renda].median()
    )

    # Maior exclusão digital e menor renda.
    criterio_prioridade = (
        (dados[coluna_internet] > mediana_internet)
        & (dados[coluna_renda] < mediana_renda)
    )

    dados["prioridade"] = np.where(
        criterio_prioridade,
        "Prioridade potencial",
        "Demais municípios"
    )

    return dados, mediana_internet, mediana_renda
