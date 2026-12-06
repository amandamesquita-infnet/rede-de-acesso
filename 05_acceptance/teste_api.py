
"""
Testes automatizados de aceitação da API.

Projeto Rede de Acesso.

Os testes utilizam um modelo simulado para verificar
o comportamento da API em condições controladas.

A qualidade preditiva do modelo real é avaliada
separadamente nos artefatos da fase de Modeling.
"""

import sys
import time
import unittest

from pathlib import Path
from unittest.mock import patch


# Permite executar o arquivo a partir da raiz do projeto.
RAIZ_PROJETO = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(RAIZ_PROJETO)
)


from fastapi.testclient import TestClient

import api


TEXTO_VALIDO = (
    "Foram realizados cursos de alfabetização digital "
    "para a população."
)


# Resultado simulado para testar o contrato da API.
RESULTADO_SIMULADO = {
    "categoria_sugerida": "INCLUSAO_CAPACITACAO_DIGITAL",
    "confianca": 0.80,
    "pontuacoes": {
        "INCLUSAO_CAPACITACAO_DIGITAL": 0.80,
        "CONECTIVIDADE_INFRAESTRUTURA": 0.05,
        "USO_E_SETOR_DE_TELECOMUNICACOES": 0.05,
        "GESTAO_POLITICAS_PUBLICAS": 0.05,
        "RADIODIFUSAO": 0.03,
        "ENDERECAMENTO_CORREIOS": 0.02
    }
}


def inferencia_lenta(*args, **kwargs):

    """
    Simula uma inferência que ultrapassa
    o limite de espera configurado no teste.
    """

    time.sleep(0.8)

    return RESULTADO_SIMULADO


class TestesAPI(unittest.TestCase):

    def setUp(self):

        # Substitui o carregamento real do modelo.
        carregamento = patch.object(
            api,
            "carregar_analisador",
            return_value=object()
        )

        carregamento.start()

        self.addCleanup(
            carregamento.stop
        )

        # Inicializa uma instância isolada da API.
        self.cliente = self.enterContext(
            TestClient(
                api.app,
                raise_server_exceptions=False
            )
        )


    def test_01_status_api(self):

        resposta = self.cliente.get("/")

        self.assertEqual(
            resposta.status_code,
            200
        )

        self.assertTrue(
            resposta.json()["modelo_carregado"]
        )


    def test_02_listagem_municipios(self):

        resposta = self.cliente.get(
            "/municipios"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        dados = resposta.json()

        self.assertEqual(
            dados["quantidade"],
            5570
        )

        self.assertEqual(
            len(dados["municipios"]),
            5570
        )


    def test_03_consulta_municipio(self):

        resposta = self.cliente.get(
            "/municipios/1101757"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        dados = resposta.json()

        self.assertEqual(
            dados["codigo_ibge"],
            "1101757"
        )

        self.assertAlmostEqual(
            dados["percentual_sem_internet"],
            25.43
        )

        self.assertAlmostEqual(
            dados["renda_mediana_per_capita"],
            808.0
        )


    def test_04_municipio_inexistente(self):

        resposta = self.cliente.get(
            "/municipios/0000000"
        )

        self.assertEqual(
            resposta.status_code,
            404
        )


    def test_05_comparacao_municipios(self):

        resposta = self.cliente.post(
            "/comparacao",
            json={
                "codigos_ibge": [
                    "1101757",
                    "1100023"
                ]
            }
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        self.assertEqual(
            resposta.json()["quantidade"],
            2
        )


    def test_06_listagem_noticias(self):

        resposta = self.cliente.get(
            "/noticias"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        dados = resposta.json()

        self.assertGreater(
            dados["quantidade"],
            0
        )

        self.assertEqual(
            dados["quantidade"],
            len(dados["noticias"])
        )


    def test_07_classificacao_valida(self):

        with patch.object(
            api,
            "analisar_texto",
            return_value=RESULTADO_SIMULADO
        ):

            resposta = self.cliente.post(
                "/processar_texto",
                json={"texto": TEXTO_VALIDO}
            )

        self.assertEqual(
            resposta.status_code,
            200
        )

        dados = resposta.json()

        self.assertEqual(
            dados["categoria_sugerida"],
            "INCLUSAO_CAPACITACAO_DIGITAL"
        )

        self.assertEqual(
            dados["tipo_analise"],
            "classificacao"
        )

        self.assertEqual(
            len(dados["pontuacoes"]),
            6
        )


    def test_08_texto_curto(self):

        resposta = self.cliente.post(
            "/processar_texto",
            json={"texto": "Oi"}
        )

        self.assertEqual(
            resposta.status_code,
            422
        )

        self.assertEqual(
            resposta.json()["codigo"],
            "ENTRADA_INVALIDA"
        )

        self.assertEqual(
            resposta.json()["erros"][0]["tipo"],
            "string_too_short"
        )


    def test_09_texto_acima_do_limite(self):

        resposta = self.cliente.post(
            "/processar_texto",
            json={"texto": "a" * 5001}
        )

        self.assertEqual(
            resposta.status_code,
            422
        )

        self.assertEqual(
            resposta.json()["erros"][0]["tipo"],
            "string_too_long"
        )


    def test_10_campo_obrigatorio_ausente(self):

        resposta = self.cliente.post(
            "/processar_texto",
            json={}
        )

        self.assertEqual(
            resposta.status_code,
            422
        )

        self.assertEqual(
            resposta.json()["erros"][0]["tipo"],
            "missing"
        )


    def test_11_campo_adicional(self):

        resposta = self.cliente.post(
            "/processar_texto",
            json={
                "texto": TEXTO_VALIDO,
                "campo_extra": "invalido"
            }
        )

        self.assertEqual(
            resposta.status_code,
            422
        )

        self.assertEqual(
            resposta.json()["erros"][0]["tipo"],
            "extra_forbidden"
        )


    def test_12_modelo_indisponivel(self):

        with patch.dict(
            api.MOTORES,
            {"analise": None}
        ):

            resposta = self.cliente.post(
                "/processar_texto",
                json={"texto": TEXTO_VALIDO}
            )

            self.assertEqual(
                resposta.status_code,
                503
            )

            self.assertEqual(
                resposta.json()["codigo"],
                "MODELO_INDISPONIVEL"
            )

            # A indisponibilidade do modelo não deve
            # impedir o acesso aos indicadores.
            consulta = self.cliente.get(
                "/municipios"
            )

            self.assertEqual(
                consulta.status_code,
                200
            )


    def test_13_timeout_servidor(self):

        # Reduz temporariamente o limite de espera
        # para evitar um teste demorado.
        with patch.object(
            api,
            "TIMEOUT_INFERENCIA",
            0.1
        ), patch.object(
            api,
            "analisar_texto",
            side_effect=inferencia_lenta
        ):

            resposta = self.cliente.post(
                "/processar_texto",
                json={"texto": TEXTO_VALIDO}
            )

            self.assertEqual(
                resposta.status_code,
                504
            )

            self.assertEqual(
                resposta.json()["codigo"],
                "TIMEOUT_INFERENCIA"
            )


    def test_14_modelo_ocupado(self):

        api.BLOQUEIO_MODELO.acquire()

        try:

            resposta = self.cliente.post(
                "/processar_texto",
                json={"texto": TEXTO_VALIDO}
            )

            self.assertEqual(
                resposta.status_code,
                503
            )

            self.assertEqual(
                resposta.json()["codigo"],
                "MODELO_OCUPADO"
            )

        finally:

            api.BLOQUEIO_MODELO.release()


    def test_15_erro_interno(self):

        with patch.object(
            api,
            "analisar_texto",
            side_effect=RuntimeError(
                "Falha simulada para teste."
            )
        ):

            resposta = self.cliente.post(
                "/processar_texto",
                json={"texto": TEXTO_VALIDO}
            )

            self.assertEqual(
                resposta.status_code,
                500
            )

            self.assertEqual(
                resposta.json()["codigo"],
                "ERRO_INTERNO"
            )


    def test_16_documentacao_openapi(self):

        resposta = self.cliente.get(
            "/openapi.json"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        dados = resposta.json()

        retornos = dados["paths"][
            "/processar_texto"
        ]["post"]["responses"]

        for codigo in [
            "200",
            "422",
            "500",
            "503",
            "504"
        ]:

            self.assertIn(
                codigo,
                retornos
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
