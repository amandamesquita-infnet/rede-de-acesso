
# Rede de Acesso

**Radar de Inclusão Digital e Conectividade nos Municípios Brasileiros**

Projeto de Bloco — Inteligência Artificial Aplicada

Autora: Amanda Mesquita

## 1. Sobre o Projeto

O Rede de Acesso é uma aplicação interativa de Ciência de Dados desenvolvida para explorar desigualdades territoriais relacionadas ao acesso domiciliar à internet e à renda nos municípios brasileiros.

A solução integra dados públicos, análise exploratória, visualizações interativas, uma API própria, classificação temática com modelo local e um Assistente ESG com memória conversacional.

O projeto foi desenvolvido progressivamente ao longo dos Testes de Performance e consolidado na entrega final do Projeto de Bloco.

## 2. Problema de Negócio

O projeto é orientado pela seguinte questão:

> Quais municípios brasileiros apresentam maiores limitações de acesso digital e como essa condição se relaciona com indicadores de renda?

A solução busca apoiar gestores públicos e analistas na identificação de territórios potencialmente prioritários para diagnósticos e ações de inclusão digital.

A análise possui caráter descritivo e comparativo, sem estabelecer relações causais entre renda e acesso à internet.

## 3. ESG e Agenda 2030

O projeto está associado principalmente à dimensão social (Social) do ESG, por explorar desigualdades socioeconômicas e digitais.

| ODS | Relação com o projeto | Possibilidade de aplicação |
|---|---|---|
| ODS 4 — Educação de Qualidade | Conectividade como condição relevante para o acesso a recursos educacionais digitais | Identificar territórios para investigar barreiras de acesso à educação digital |
| ODS 9 — Indústria, Inovação e Infraestrutura | Diferenças territoriais de acesso à internet | Subsidiar diagnósticos e planejamento de iniciativas de conectividade |
| ODS 10 — Redução das Desigualdades | Análise conjunta de renda e exclusão digital | Identificar municípios com vulnerabilidades socioeconômicas e digitais simultâneas |

A aplicação oferece apoio informacional à tomada de decisão. Não mede diretamente impactos educacionais, investimentos em infraestrutura ou resultados de políticas públicas.

## 4. Fontes de Dados

| Fonte | Dados utilizados | Obtenção |
|---|---|---|
| IBGE — Censo Demográfico 2022 | Percentual de domicílios sem conexão domiciliar à internet | API SIDRA |
| IBGE — Censo Demográfico 2022 | Rendimento domiciliar mediano mensal per capita | API SIDRA |
| Ministério das Comunicações | Títulos, datas, resumos e links de notícias | Web Scraping histórico e API REST na versão final |
| Usuário | Informações municipais complementares | Upload de CSV |

### Fontes oficiais

- [IBGE — Tabela SIDRA 9936](https://sidra.ibge.gov.br/tabela/9936)
- [IBGE — Tabela SIDRA 10295](https://sidra.ibge.gov.br/tabela/10295)
- [Ministério das Comunicações](https://www.gov.br/mcom/pt-br)

### Características da base integrada

- 5.570 registros municipais.
- Quatro variáveis.
- Dois indicadores quantitativos principais.
- Nenhum valor ausente nas variáveis analisadas.
- Integração realizada pelo código IBGE.

Os dados municipais são referentes ao Censo Demográfico 2022 e não representam medições em tempo real.

A base textual final contém 198 notícias, coletadas em quatro páginas mensais do Ministério das Comunicações, com publicações entre 01/09/2026 e 04/12/2026. A base histórica de 89 notícias de outubro e novembro permanece preservada.

## 5. Metodologia de Ciência de Dados

O desenvolvimento utiliza como referência as metodologias CRISP-DM e Team Data Science Process (TDSP).

O projeto contempla o ciclo de compreensão do problema, aquisição, preparação e exploração dos dados, modelagem, avaliação, implantação e aceitação.

| Fase do TDSP | Artefatos |
|---|---|
| Business Understanding | [Project Charter](01_business_understanding/project_charter.md) |
| Data Ingest and Understanding | [Data Summary Report](02_data_ingest_understanding/data_summary_report.md), scripts de coleta e bases processadas |
| Modeling | [Escolha do Modelo](docs/escolha_do_modelo.md), banco de provas, scripts e resultados comparativos |
| Deployment | Código da aplicação, FastAPI e instruções de execução |
| Customer Acceptance | [Testes automatizados da API](05_acceptance/teste_api.py) e registros de validação |

O fluxo consolidado é:

Coleta → Tratamento → Integração → Exploração → Modelagem → Avaliação → Implantação → Interação com o usuário.

O desenvolvimento foi iterativo. Os resultados dos testes e os feedbacks recebidos nos TPs orientaram os aprimoramentos realizados na versão final.

## 6. Arquitetura da Solução

```mermaid
flowchart TD
    A[API SIDRA - IBGE] --> C[Coleta e tratamento]
    B[Portal do MCom] --> C
    C --> D[Arquivos CSV processados]
    D --> E[FastAPI]
    E --> F[Cliente HTTP centralizado]
    F --> G[Streamlit]
    E --> H[Modelo local MiniLM]
    H --> E
    G --> I[Análise exploratória com Pandas]
    I --> J[Visualizações e priorização]
    I --> K[Contexto factual]
    K --> L[Prompt e memória conversacional]
    L --> M[Groq - GPT-OSS-20B]
    M --> G
    N[Upload CSV] --> G
```

A arquitetura separa a coleta de dados, a disponibilização dos indicadores, o processamento de textos e a interface de apresentação.

As requisições HTTP da interface são centralizadas em `src/cliente_api.py`.

## 7. Funcionalidades da Aplicação

A navegação multipágina utiliza os recursos `st.navigation` e `st.Page` do Streamlit.

| Página | Funcionalidades |
|---|---|
| Início | Apresentação do problema, objetivos, fontes, ODS e limitações |
| Análise Municipal | Filtros por UF e município, métricas comparativas, gráfico de dispersão, priorização territorial e exportação |
| Notícias | 198 notícias, filtros temporais, busca textual, distribuição mensal, nuvem de palavras, frequência de termos e exportação CSV/TXT |
| Análise com Modelo Local | Classificação temática zero-shot e pontuações por categoria |
| Assistente ESG | Interpretação de indicadores, sugestões de aplicação e memória conversacional |
| Dados Complementares | Upload, validação, integração e exportação de CSV |
| API | Demonstração dos serviços disponibilizados pela FastAPI |

## 8. Análise Exploratória e Priorização Territorial

A versão final incorpora um gráfico de dispersão interativo que relaciona:

- Renda mediana domiciliar per capita, no eixo horizontal.
- Percentual de domicílios sem internet, no eixo vertical.

Cada ponto representa um município.

O usuário pode analisar a unidade da federação selecionada ou o conjunto nacional.

As linhas de referência correspondem às medianas dos indicadores municipais do recorte.

### Critério de priorização

Um município é classificado como potencialmente prioritário quando apresenta simultaneamente:

1. Percentual de domicílios sem internet superior à mediana municipal do recorte.
2. Renda mediana per capita inferior à mediana das rendas medianas municipais do recorte.

Os cálculos são realizados pelo módulo:

`src/analise_indicadores.py`

A mesma função é reutilizada no Assistente ESG, garantindo consistência metodológica entre as funcionalidades.

### Resultados observados

| Indicador | Brasil | Rondônia |
|---|---:|---:|
| Municípios analisados | 5.570 | 52 |
| Mediana municipal sem internet | 19,015% | 12,57% |
| Mediana das rendas medianas municipais | R$ 900,00 | R$ 902,00 |
| Municípios potencialmente prioritários | 2.142 | 19 |
| Proporção de prioritários | 38,46% | 36,54% |

### Exemplo de aplicação

Vale do Anari (RO) apresenta:

- 25,43% de domicílios sem internet.
- R$ 808,00 de renda mediana domiciliar per capita.

O município atende aos dois critérios exploratórios de priorização em Rondônia.

O gestor pode utilizar esse resultado para selecionar localidades que mereçam investigação complementar antes de definir ações ou investimentos.

A classificação é relativa ao recorte e não constitui um critério oficial de distribuição de recursos públicos.

## 9. Web Scraping

A coleta original foi realizada utilizando Requests e BeautifulSoup.

O script:

`02_data_ingest_understanding/coleta_noticias_mcom.py`

percorre as páginas mensais de outubro e novembro de 2026, utilizando paginação e acesso às páginas individuais para recuperar as datas originais de publicação.

O resultado foi armazenado em:

`02_data_ingest_understanding/data/noticias_mcom.csv`

A base histórica contém 89 notícias, sem valores ausentes ou links duplicados no diagnóstico realizado em 06/12/2026.

A coleta é executada separadamente do dashboard. A aplicação utiliza o arquivo processado e versionado, sem depender de novas requisições ao portal durante sua execução.

### Escolha da técnica e mudança na fonte externa

Na coleta original, os elementos necessários estavam disponíveis diretamente no HTML, permitindo utilizar Requests e BeautifulSoup sem automação de navegador.

Durante a revisão final, em 06/12/2026, foram realizados novos diagnósticos nas páginas mensais do portal.

As requisições retornaram HTTP 200, mas os seletores HTML utilizados anteriormente não localizaram os registros.

O portal havia anunciado uma atualização de sua plataforma em novembro de 2026, o que constitui uma possível explicação para a alteração observada.

Também foi investigada uma alternativa de obtenção dos dados por API REST. Essa investigação foi interrompida por uma resposta HTTP 404 na consulta ao robots.txt, antes da validação dos endpoints candidatos.

Portanto:

- A coleta histórica permanece preservada.
- Na primeira rodada de diagnósticos, a ampliação temporal ainda não havia sido concluída. Essa pendência foi resolvida na investigação complementar descrita a seguir.
- A reprodução da coleta atual depende da adaptação à nova estrutura do portal.
- Os diagnósticos iniciais não permitiram determinar a necessidade de Selenium. A investigação complementar demonstrou sua utilidade para identificar o carregamento dinâmico e descobrir a API utilizada pelo portal.

Os scripts de diagnóstico estão disponíveis em:

- [Diagnóstico do scraping](02_data_ingest_understanding/diagnostico_scraping_mcom.py)
- [Investigação do HTML](02_data_ingest_understanding/investigar_html_mcom.py)
- [Diagnóstico da API externa](02_data_ingest_understanding/diagnostico_api_mcom.py)

Essa ocorrência representa uma limitação da dependência de fontes externas e uma oportunidade de manutenção futura.

### Investigação complementar com Selenium

Em 06/12/2026, a investigação foi retomada para verificar
o comportamento do portal após as mudanças observadas.

A consulta ao HTML original com Requests não localizou
links candidatos de notícias de novembro. O Selenium,
após a renderização da página, identificou 24 links.

| Verificação | HTML original | HTML renderizado |
|---|---:|---:|
| Tamanho observado | 496.213 bytes | 522.942 bytes |
| Elementos article.entry | 0 | 0 |
| Links candidatos de notícias | 0 | 24 |

O navegador também permitiu identificar requisições
XHR com respostas em JSON.

O endpoint mensal identificado foi:

https://www.gov.br/mcom/++api++/pt-br/noticias/2026/novembro

A consulta direta com Requests retornou HTTP 200,
sem necessidade de utilizar cookies ou credenciais
do navegador.

### Estratégia de aquisição selecionada

A versão final utiliza a API REST identificada no
portal institucional.

O Selenium foi utilizado como ferramenta de diagnóstico,
não como dependência obrigatória do coletor definitivo.

O novo coletor implementa paginação, validação de
domínio e protocolo, consulta ao robots.txt, intervalo
entre requisições e verificação de completude.

### Resultado da nova coleta

| Mês | Páginas | Itens recuperados | Excluídos | Notícias válidas |
|---|---:|---:|---:|---:|
| Setembro | 2 | 33 | 10 | 23 |
| Outubro | 2 | 45 | 0 | 45 |
| Novembro | 5 | 106 | 1 | 105 |
| Dezembro | 1 | 25 | 0 | 25 |
| Total | 10 | 209 | 11 | 198 |

Foram recuperados todos os itens informados pela API.
Nove registros foram excluídos por apresentarem data
fora do mês consultado e dois por não serem notícias.

A nova base apresenta quatro colunas, 198 registros,
ausência de campos nulos ou vazios e ausência de links
duplicados.

As 89 notícias históricas foram recuperadas, sem
divergências nas respectivas datas. Foram incorporadas
109 notícias adicionais, representando crescimento
de 122,47% em relação à base anterior.

O mês de dezembro possui cobertura parcial.

### Reprodução da coleta

A aquisição é independente da execução do dashboard.

```powershell
python 02_data_ingest_understanding/coleta_noticias_mcom_api.py
```

O coletor gera noticias_mcom_api.csv como base candidata.
A substituição da base oficial deve ocorrer somente
após conferência dos resultados.

Para reproduzir os diagnósticos com Selenium:

```powershell
python -m pip install -r requirements-diagnostico.txt
python 02_data_ingest_understanding/diagnostico_selenium_mcom.py
python 02_data_ingest_understanding/validar_api_mcom.py
```

Os diagnósticos com Selenium exigem navegador Chrome
compatível com o ambiente utilizado.

### Artefatos da nova aquisição

- [Diagnóstico Selenium](02_data_ingest_understanding/diagnostico_selenium_mcom.py)
- [Validação da API externa](02_data_ingest_understanding/validar_api_mcom.py)
- [Diagnóstico da paginação](02_data_ingest_understanding/diagnostico_paginacao_mcom.py)
- [Novo coletor](02_data_ingest_understanding/coleta_noticias_mcom_api.py)
- [Base histórica](02_data_ingest_understanding/data/noticias_mcom_historico_tp3.csv)
- [Base atual](02_data_ingest_understanding/data/noticias_mcom.csv)
- [Dependências de diagnóstico](requirements-diagnostico.txt)

A disponibilidade futura da API externa não é garantida.
A aplicação utiliza uma base local previamente processada
e não depende da atualização da fonte a cada execução.

## 10. FastAPI

A API própria disponibiliza os dados processados e o serviço de classificação temática.

Versão da API: **1.2.0**.

### Endpoints

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/` | Verificar disponibilidade da API e do modelo |
| GET | `/municipios` | Listar os indicadores municipais |
| GET | `/municipios/{codigo_ibge}` | Consultar um município |
| GET | `/noticias` | Listar as notícias coletadas |
| POST | `/comparacao` | Comparar municípios |
| POST | `/processar_texto` | Realizar classificação temática |

Documentação interativa, disponível durante a execução local:

- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

### Tratamento de erros

A API possui modelos Pydantic para validação de entradas e padronização das respostas.

| Código HTTP | Tratamento |
|---|---|
| 200 | Solicitação processada |
| 404 | Município inexistente |
| 422 | Entrada inválida, com resposta personalizada |
| 500 | Erro interno inesperado |
| 503 | Modelo indisponível ou ocupado |
| 504 | Tempo limite de inferência excedido |

O tempo limite de espera pela inferência no servidor é de 20 segundos.

O cliente utiliza um timeout de 30 segundos para a rota de classificação.

A inferência é executada em uma thread dedicada, com controle de concorrência para evitar a execução simultânea de novas análises enquanto o modelo estiver ocupado.

O timeout HTTP não interrompe necessariamente uma inferência já iniciada. O bloqueio é mantido até a conclusão efetiva do processamento.

## 11. Modelo Local

O projeto utiliza:

[MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli](https://huggingface.co/MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli)

Sua finalidade é realizar classificação temática zero-shot de textos em seis categorias:

- Radiodifusão.
- Conectividade e infraestrutura.
- Endereçamento e Correios.
- Inclusão e capacitação digital.
- Uso e setor de telecomunicações.
- Gestão e políticas públicas.

O modelo é carregado durante o ciclo de vida da FastAPI, evitando o recarregamento dos pesos a cada requisição.

### Avaliação comparativa

Foram avaliados dois modelos utilizando o mesmo banco de provas, composto por 30 notícias reais rotuladas manualmente.

| Métrica | mDeBERTa | MiniLMv2 |
|---|---:|---:|
| Acertos | 8/30 | 14/30 |
| Acurácia | 26,67% | 46,67% |
| Tempo de carregamento | 3,67 s | 3,85 s |
| Tempo total de inferência | 7,37 s | 2,04 s |
| Tempo médio por notícia | 0,25 s | 0,07 s |
| Pico de memória CUDA | 556,00 MB | 418,71 MB |

Os resultados foram obtidos no benchmark original do TP4, utilizando GPU NVIDIA RTX 3050 Laptop.

O MiniLMv2 foi selecionado por apresentar o melhor equilíbrio entre desempenho no banco de provas e custo computacional entre os candidatos avaliados.

A acurácia obtida demonstra limitações relevantes. Por isso, a classificação é apresentada como sugestão temática, sujeita à revisão humana.

A avaliação completa está em:

[Escolha do modelo local](docs/escolha_do_modelo.md)

### Validação em CPU

Na preparação da versão final, o modelo também foi executado em ambiente local utilizando CPU.

Em um teste individual, foram observados:

- Tempo de carregamento: 2,36 segundos.
- Tempo de inferência: 0,13 segundo.

Esses valores correspondem a uma execução específica e não substituem o benchmark comparativo do TP4.

### Exemplo real de inferência pela API

Teste realizado em 06/12/2026.

Requisição:

```json
{
  "texto": "Foram realizados cursos de alfabetização digital e capacitação tecnológica para idosos e pessoas de baixa renda."
}
```

Resposta real — HTTP 200:

```json
{
  "tipo_analise": "classificacao",
  "texto": "Foram realizados cursos de alfabetização digital e capacitação tecnológica para idosos e pessoas de baixa renda.",
  "categoria_sugerida": "INCLUSAO_CAPACITACAO_DIGITAL",
  "confianca": 0.8455876708030701,
  "pontuacoes": {
    "INCLUSAO_CAPACITACAO_DIGITAL": 0.8455876708030701,
    "USO_E_SETOR_DE_TELECOMUNICACOES": 0.07599496841430664,
    "CONECTIVIDADE_INFRAESTRUTURA": 0.045562732964754105,
    "RADIODIFUSAO": 0.018001561984419823,
    "ENDERECAMENTO_CORREIOS": 0.008909797295928001,
    "GESTAO_POLITICAS_PUBLICAS": 0.005943172611296177
  },
  "motor": "multilingual-MiniLMv2-L6-mnli-xnli"
}
```

A categoria sugerida foi Inclusão e Capacitação Digital, com pontuação aproximada de 84,56%.

A pontuação não representa probabilidade calibrada de acerto.

## 12. Assistente ESG

O Assistente ESG utiliza o modelo `openai/gpt-oss-20b`, acessado pela API da Groq.

Seu objetivo é facilitar a interpretação dos indicadores municipais por meio de perguntas em linguagem natural.

### Separação entre cálculos e interpretação

Python e Pandas são responsáveis pelos cálculos determinísticos.

O contexto fornecido ao LLM contém:

- Quantidade de municípios válidos.
- Média dos percentuais municipais sem internet.
- Mediana dos percentuais municipais sem internet.
- Mediana das rendas medianas municipais.
- Municípios com indicadores extremos.
- Quantidade de municípios potencialmente prioritários.
- Até cinco exemplos prioritários.
- Critérios de classificação e limitações metodológicas.

O LLM interpreta os fatos previamente calculados, sem receber a responsabilidade de produzir os indicadores estatísticos.

### Memória conversacional

O histórico é armazenado temporariamente em `st.session_state`.

A janela enviada à API contém até três interações anteriores completas, além da pergunta atual.

A alteração da UF reinicia o contexto conversacional. O usuário também pode limpar a conversa manualmente.

Somente interações concluídas com sucesso são incorporadas à memória.

### Configuração do LLM

| Parâmetro | Configuração |
|---|---|
| Modelo | openai/gpt-oss-20b |
| Temperatura | 0.2 |
| Limite de tokens | 2048 |
| Esforço de raciocínio | low |
| Retorno do raciocínio | Desativado |
| Timeout HTTP | 30 segundos |

O limite de tokens foi ampliado após a ocorrência de uma resposta inválida em uma pergunta mais complexa sobre os ODS.

Após o ajuste, a pergunta foi respondida com sucesso. A causa exata da falha anterior não foi confirmada isoladamente.

### Prompt Engineering

O prompt de sistema estabelece o papel do assistente, os fatos disponíveis, as regras de interpretação e os limites da resposta.

O modelo é orientado a:

- Responder em português.
- Utilizar os fatos fornecidos pela aplicação.
- Não modificar os resultados calculados.
- Não inventar dados.
- Evitar interpretações causais.
- Distinguir observações de sugestões de ação.
- Reconhecer informações indisponíveis.
- Relacionar os indicadores aos ODS quando pertinente.

### Evidência de memória conversacional

Teste realizado com os indicadores de Rondônia:

**Pergunta:** Qual é a renda mediana per capita de Vale do Anari?

**Resposta:** A renda mediana per capita de Vale do Anari é R$ 808,00.

**Pergunta:** E qual é o percentual de domicílios sem internet nesse município?

**Resposta:** O percentual de domicílios sem internet em Vale do Anari é 25,43%.

**Pergunta:** Qual é a população desse município?

**Resposta:** O painel não contém informação sobre a população de Vale do Anari.

O teste demonstrou a preservação do contexto e o reconhecimento da ausência de uma variável não disponibilizada ao modelo.

Esses resultados não garantem a ausência de erros ou alucinações em outras interações.

## 13. Tecnologias Utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Desenvolvimento e processamento |
| Pandas e NumPy | Integração e análise de dados |
| Streamlit | Dashboard interativo |
| Altair | Visualização interativa |
| Matplotlib e WordCloud | Análise textual |
| FastAPI e Uvicorn | Serviços HTTP |
| Pydantic | Validação e contratos de resposta |
| Requests | Requisições HTTP |
| BeautifulSoup | Web Scraping histórico e diagnóstico de HTML |
| Selenium | Investigação do conteúdo renderizado e descoberta da API externa |
| Requests | Consumo de APIs e aquisição textual estruturada |
| PyTorch e Transformers | Inferência local |
| Hugging Face | Distribuição dos modelos |
| Groq API | Inteligência artificial generativa |
| unittest e TestClient | Testes automatizados |
| Git e GitHub | Controle de versão |

## 14. Como Executar o Projeto Localmente

A versão final foi executada e testada em Windows, com Python 3.14.10 e ambiente virtual.

O modelo local foi validado em CPU, não sendo obrigatória a utilização de GPU.

### 1. Clonar o repositório

```powershell
git clone https://github.com/amandamesquita-infnet/rede-de-acesso.git
cd rede-de-acesso
```

### 2. Criar o ambiente virtual

```powershell
py -3.14 -m venv .venv
```

### 3. Ativar o ambiente virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

Caso o PowerShell bloqueie a execução do script:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar as dependências

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

O arquivo `requirements.txt` contém as versões registradas para o ambiente do projeto.

O arquivo `requirements-api.txt` referencia os mesmos requisitos, evitando configurações divergentes.

### 5. Baixar o modelo local

Antes de iniciar a FastAPI, execute:

```powershell
python src\baixar_modelo.py
```

O modelo será salvo em:

`modelos/minilm_multilingual/`

Essa etapa requer conexão com a internet e espaço disponível em disco.

Os arquivos do modelo ocupam aproximadamente 445 MB, sem considerar as dependências Python.

Após o download, o modelo pode ser carregado localmente, sem chamadas a serviços externos durante a inferência.

### 6. Configurar a chave da Groq

Esta etapa é necessária para utilizar o Assistente ESG.

Obtenha uma chave válida em:

https://console.groq.com/keys

Crie um arquivo chamado `.env` na raiz do projeto.

```text
GROQ_API_KEY=sua_chave_da_groq
```

Substitua o valor de exemplo pela chave real.

O arquivo `.env` está excluído do versionamento pelo `.gitignore`.

As demais funcionalidades podem ser utilizadas sem a chave da Groq.

### 7. Iniciar a FastAPI

Em um terminal com o ambiente virtual ativado:

```powershell
python -m uvicorn api:app --reload
```

Acesse:

http://127.0.0.1:8000/

O campo `modelo_carregado` deverá retornar `true` quando o modelo estiver disponível.

Documentação interativa:

http://127.0.0.1:8000/docs

Mantenha esse terminal em execução.

### 8. Iniciar o Streamlit

Abra outro terminal na raiz do projeto e ative o ambiente virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Execute:

```powershell
python -m streamlit run app.py
```

A aplicação estará disponível normalmente em:

http://localhost:8501

### Configuração alternativa do endereço da API

Por padrão, a interface utiliza:

http://127.0.0.1:8000

O endereço pode ser configurado pela variável de ambiente `REDE_API_URL`, antes da inicialização do Streamlit.

Exemplo no PowerShell:

```powershell
$env:REDE_API_URL = "http://127.0.0.1:8000"
python -m streamlit run app.py
```

### Observações sobre a reprodução

Os arquivos CSV processados necessários à aplicação estão versionados no repositório.

Não é necessário executar novamente os scripts de coleta para iniciar o dashboard.

A execução do modelo local depende do download prévio dos pesos.

O Assistente ESG depende de conexão com a internet, credencial válida e disponibilidade do serviço da Groq.

A implantação validada nesta etapa é local. As URLs localhost não correspondem a um serviço público hospedado.

## 15. Testes Automatizados

A suíte de testes de aceitação pode ser executada com:

```powershell
python 05_acceptance\teste_api.py
```

Resultado observado em 06/12/2026:

```text
Ran 16 tests in 1.538s

OK
```

Foram aprovados os 16 testes executados.

A suíte verifica:

- Disponibilidade da API.
- Consulta e listagem de municípios.
- Comparação de indicadores.
- Listagem de notícias.
- Contrato de classificação.
- Validação de entradas inválidas.
- Indisponibilidade do modelo.
- Timeout no servidor.
- Recusa de processamento com o modelo ocupado.
- Tratamento de erro interno.
- Documentação OpenAPI.

Os testes de classificação, timeout, indisponibilidade e erro interno utilizam simulações controladas.

As mensagens de erro apresentadas durante alguns testes são intencionais.

A aprovação da suíte não representa a acurácia do modelo nem uma avaliação exaustiva da aplicação.

Arquivos de evidência:

- [Código dos testes](05_acceptance/teste_api.py)
- [Registro da execução](05_acceptance/resultado_testes_api.txt)

## 16. Segurança e Uso Responsável

O projeto adota medidas para reduzir riscos relacionados às credenciais, aos dados e à interpretação dos resultados.

- Chaves de API não são incluídas no código-fonte.
- O arquivo `.env` permanece fora do versionamento.
- O ambiente virtual e os pesos do modelo não são enviados ao GitHub.
- Os dados públicos podem ser armazenados temporariamente em cache.
- A memória conversacional permanece associada à sessão do usuário.
- Os dados complementares não são enviados ao Assistente ESG.
- As classificações e interpretações produzidas por IA devem ser verificadas.
- Os resultados não devem ser utilizados como critérios automáticos e definitivos de distribuição de recursos.

## 17. Limitações e Trabalhos Futuros

As principais limitações identificadas são:

- Os indicadores municipais representam o Censo Demográfico 2022.
- A associação entre renda e conectividade não estabelece causalidade.
- A priorização utiliza critérios relativos ao recorte.
- A média dos percentuais municipais não representa o percentual agregado de domicílios da UF.
- A mediana das rendas medianas municipais não corresponde necessariamente à renda mediana da população estadual.
- O banco de provas do modelo local contém apenas 30 exemplos.
- A acurácia obtida limita a utilização autônoma da classificação temática.
- O Assistente ESG possui contexto factual limitado e pode produzir interpretações imprecisas.
- A atualização do portal do Ministério das Comunicações exige revisão futura da coleta.
- A base de notícias não mede diretamente a evolução da inclusão digital.

Entre as possibilidades de evolução estão a incorporação de séries temporais, indicadores de infraestrutura e qualidade da conexão, ampliação do banco de provas e avaliação com usuários reais.

## 18. Uso de Inteligência Artificial no Desenvolvimento

- ChatGPT — OpenAI: revisão do projeto.
- Groq API — GPT-OSS-20B: interpretação dos indicadores e memória conversacional na aplicação.
- Hugging Face — multilingual-MiniLMv2-L6-mnli-xnli: classificação temática zero-shot.

Os cálculos quantitativos são realizados pelo código Python.

Os resultados e as respostas dos modelos são submetidos à avaliação crítica, respeitando as limitações metodológicas do projeto.

## 19. Repositório

https://github.com/amandamesquita-infnet/rede-de-acesso

Rede de Acesso — Projeto de Bloco de Inteligência Artificial Aplicada.



## 20. Documentação Metodológica Consolidada

A documentação do Projeto de Bloco está organizada de acordo com as fases do TDSP e as atividades do CRISP-DM.

| Artefato | Acesso |
|---|---|
| Project Charter | [Business Understanding](01_business_understanding/project_charter.md) |
| Data Summary Report | [Data Ingest and Understanding](02_data_ingest_understanding/data_summary_report.md) |
| Model Evaluation Report | [Modeling](03_modeling/model_evaluation_report.md) |
| Deployment Guide | [Deployment](04_deployment/deployment_guide.md) |
| Acceptance Report | [Customer Acceptance](05_acceptance/acceptance_report.md) |
| Aplicação do CRISP-DM | [Documentação metodológica](docs/crisp_dm.md) |
| Escolha original do modelo | [Benchmark do TP4](docs/escolha_do_modelo.md) |
| Testes automatizados | [Suíte de testes](05_acceptance/teste_api.py) |
| Evidência dos testes | [Registro da execução](05_acceptance/resultado_testes_api.txt) |



## 21. Validação Funcional da Versão Final

Em 06/12/2026, foi realizada a validação integrada das sete páginas da aplicação.

| Modalidade | Executados | Aprovados |
|---|---:|---:|
| Testes automatizados da FastAPI | 16 | 16 |
| Verificações funcionais manuais | 30 | 30 |

Todas as verificações funcionais executadas foram aprovadas.

A validação contemplou a navegação, os indicadores municipais, o gráfico de dispersão, a exportação dos resultados, a análise textual, a classificação temática, o Assistente ESG, o upload de dados complementares e a integração com a FastAPI.

As limitações metodológicas e os resultados do benchmark permanecem documentados. A dificuldade de aquisição textual identificada inicialmente foi resolvida mediante investigação com Selenium e adoção da API REST.

A aprovação funcional não representa uma acurácia de 100% dos modelos de inteligência artificial.

Os resultados detalhados estão disponíveis no [Acceptance Report](05_acceptance/acceptance_report.md).

## 22. Validação Complementar da Nova Aquisição

<!-- Consolidacao da aquisicao textual - PB -->

Após a ampliação da base textual, foi realizada uma
nova rodada de validação funcional da página Notícias.

| Verificação | Resultado |
|---|---|
| Total de 198 notícias | Aprovado |
| Cobertura de quatro meses | Aprovado |
| Gráfico de distribuição mensal | Aprovado |
| Filtro de novembro: 105 notícias | Aprovado |
| Filtro de dezembro: 25 notícias | Aprovado |
| Busca textual | Aprovado |
| Busca sem resultados | Aprovado |
| Nuvem de palavras conforme filtros | Aprovado |
| Frequência de termos conforme filtros | Aprovado |
| Links das publicações | Aprovado |
| Exportação CSV | Aprovado |
| Exportação TXT | Aprovado |

Foram aprovadas 12 de 12 verificações complementares.

Essas verificações sucedem a avaliação manual inicial
de 30 casos e incluem comportamentos parcialmente
coincidentes.

O endpoint GET /noticias retornou HTTP 200 e
disponibilizou os 198 registros da base atualizada.

A atualização não alterou o banco de provas original
dos modelos de classificação.
