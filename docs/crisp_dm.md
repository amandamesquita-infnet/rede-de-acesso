
# Aplicação da Metodologia CRISP-DM

## Identificação

- Projeto: Rede de Acesso
- Autora: Amanda Amazonas Mesquita
- Revisão final: 06/12/2026

## 1. Metodologia Adotada

O projeto Rede de Acesso utiliza o CRISP-DM como referência para o desenvolvimento do ciclo de Ciência de Dados.

A organização dos artefatos e diretórios segue as fases do Team Data Science Process (TDSP).

As metodologias são utilizadas de maneira complementar.

O CRISP-DM orienta as atividades analíticas, enquanto a estrutura TDSP contribui para a organização e documentação dos entregáveis.

## 2. Business Understanding

### Objetivo

Compreender o problema de desigualdade territorial de acesso digital e definir a finalidade da solução.

### Questão de negócio

> Quais municípios brasileiros apresentam maiores limitações de acesso digital e como essa condição se relaciona com indicadores de renda?

### Atividades realizadas

- Definição do problema.
- Identificação do público-alvo.
- Delimitação do escopo.
- Definição das metas do projeto.
- Relação com ESG e Agenda 2030.
- Identificação de decisões que podem ser apoiadas pelos indicadores.
- Levantamento dos riscos e limitações.

### Resultado

Definição de uma solução acadêmica de apoio à análise territorial e à identificação de municípios potencialmente prioritários.

### Artefato

[Project Charter](../01_business_understanding/project_charter.md)

## 3. Data Understanding

### Objetivo

Identificar, adquirir e compreender os dados necessários à análise.

### Fontes

- API SIDRA do IBGE.
- Notícias do Ministério das Comunicações.
- Dados complementares enviados pelo usuário.

### Atividades realizadas

- Identificação das tabelas do Censo Demográfico 2022.
- Coleta dos indicadores municipais.
- Coleta textual histórica por Web Scraping, investigação com Selenium e aquisição final por API REST.
- Identificação das variáveis.
- Análise da cobertura municipal.
- Verificação de valores ausentes.
- Investigação das características das fontes.

### Resultados

- Base integrada com 5.570 registros municipais.
- Dois indicadores quantitativos principais.
- Base histórica com 89 notícias e base final com 198 notícias, obtida após adaptação da aquisição.
- Identificação das limitações temporais e de cobertura dos dados.

### Artefatos

- [Data Summary Report](../02_data_ingest_understanding/data_summary_report.md)
- Scripts de coleta.
- Arquivos CSV.
- Diagnósticos da fonte textual.

## 4. Data Preparation

### Objetivo

Preparar os conjuntos de dados para integração, análise e modelagem.

### Atividades realizadas

- Padronização dos identificadores municipais.
- Tratamento dos tipos de dados.
- Integração das bases pelo código IBGE.
- Conversão e tratamento das datas das notícias.
- Remoção de duplicidades na coleta textual.
- Preparação dos textos para análise.
- Construção do banco de provas.
- Criação de variáveis auxiliares.
- Validação dos indicadores utilizados na priorização.

### Resultados

A base municipal integrada apresentou 5.570 registros válidos para a análise e ausência de valores nulos nas variáveis utilizadas.

O banco de provas foi constituído por 30 notícias reais, rotuladas manualmente e distribuídas entre seis categorias.

### Artefatos

- [Integração dos dados](../02_data_ingest_understanding/integra_dados.py)
- [Base municipal integrada](../02_data_ingest_understanding/data/dados_integrados.csv)
- [Base de notícias](../02_data_ingest_understanding/data/noticias_mcom.csv)
- [Banco de provas](../03_modeling/banco_de_provas.csv)
- [Módulo de análise dos indicadores](../src/analise_indicadores.py)

## 5. Modeling

### Objetivo

Aplicar técnicas analíticas e modelos de inteligência artificial adequados aos objetivos do projeto.

### Análise exploratória

Foram desenvolvidos indicadores descritivos, comparações municipais, visualizações interativas e uma metodologia de priorização territorial baseada em medianas.

Essa metodologia é determinística e não constitui um modelo preditivo.

### Modelagem de linguagem natural

Foram avaliados dois modelos multilíngues de classificação zero-shot.

O MiniLMv2 foi selecionado após comparação de desempenho e custo computacional.

### Inteligência artificial generativa

Foi implementado um Assistente ESG com memória conversacional.

O modelo recebe fatos calculados em Python e realiza sua interpretação em linguagem natural.

### Artefatos

- [Model Evaluation Report](../03_modeling/model_evaluation_report.md)
- [Escolha do modelo](escolha_do_modelo.md)
- [Modelo local](../src/analisador_llm.py)
- [Assistente ESG](../pages/assistente_esg.py)

## 6. Evaluation

### Objetivo

Avaliar os resultados analíticos, os modelos e a adequação da solução ao problema de negócio.

### Avaliação dos dados

Foram verificadas a quantidade de registros, a completude das variáveis e a validade dos indicadores.

### Avaliação analítica

A metodologia de priorização identificou:

- 2.142 municípios potencialmente prioritários no Brasil.
- 19 municípios potencialmente prioritários em Rondônia.

A classificação foi interpretada como ferramenta exploratória de apoio à decisão.

### Avaliação do modelo local

| Modelo | Acertos | Acurácia |
|---|---:|---:|
| mDeBERTa | 8/30 | 26,67% |
| MiniLMv2 | 14/30 | 46,67% |

O MiniLMv2 apresentou melhor desempenho geral e menor custo computacional entre os candidatos avaliados.

### Avaliação do Assistente ESG

Foram observadas respostas corretas em testes de:

- Precisão factual.
- Memória conversacional.
- Reconhecimento de informações indisponíveis.

Também foram identificadas limitações interpretativas e uma falha de geração posteriormente tratada mediante ajuste de configuração.

### Avaliação funcional

A FastAPI foi submetida a 16 testes automatizados.

Todos os casos executados foram aprovados.

A avaliação funcional não equivale à avaliação preditiva dos modelos.

### Artefatos

- [Model Evaluation Report](../03_modeling/model_evaluation_report.md)
- [Acceptance Report](../05_acceptance/acceptance_report.md)
- [Testes automatizados](../05_acceptance/teste_api.py)

## 7. Deployment

### Objetivo

Disponibilizar os resultados analíticos e os serviços de inteligência artificial em uma aplicação utilizável.

### Atividades realizadas

- Desenvolvimento do dashboard Streamlit.
- Organização multipágina.
- Implementação da FastAPI.
- Integração entre interface e API.
- Carregamento local do modelo.
- Integração com a API da Groq.
- Configuração das dependências.
- Tratamento de falhas.
- Documentação dos procedimentos de execução.
- Controle de versão.

### Resultados

A aplicação foi executada localmente com os serviços Streamlit e FastAPI.

O modelo local foi validado em CPU.

O Assistente ESG foi utilizado com credencial configurada localmente.

A implantação pública não foi validada.

### Artefatos

- [Deployment Guide](../04_deployment/deployment_guide.md)
- [README](../README.md)
- [FastAPI](../api.py)
- [Streamlit](../app.py)
- [Requisitos](../requirements.txt)

## 8. Correspondência entre CRISP-DM e TDSP

| Fase CRISP-DM | Fase TDSP | Evidência principal |
|---|---|---|
| Business Understanding | Business Understanding | Project Charter |
| Data Understanding | Data Ingest and Understanding | Data Summary Report e coleta |
| Data Preparation | Data Ingest and Understanding | Scripts de tratamento e bases integradas |
| Modeling | Modeling | Modelos, banco de provas e resultados |
| Evaluation | Modeling e Customer Acceptance | Avaliação dos modelos e testes funcionais |
| Deployment | Deployment | Aplicação, API e guia de implantação |

A fase Customer Acceptance do TDSP complementa a avaliação e implantação ao registrar os critérios de funcionamento e os resultados observados.

A correspondência não representa uma equivalência rígida entre todas as atividades das duas metodologias.

## 9. Caráter Iterativo do Desenvolvimento

O projeto foi desenvolvido ao longo dos Testes de Performance e posteriormente revisado para a entrega do Projeto de Bloco.

As etapas não ocorreram de forma exclusivamente linear.

Exemplos de iteração incluem:

### Revisão da aquisição de dados

As mudanças observadas na estrutura do portal do Ministério das Comunicações exigiram o retorno à etapa de compreensão da fonte textual.

Foram desenvolvidos novos diagnósticos, utilizada a renderização com Selenium e identificada a API REST do portal. Após validar o acesso direto e corrigir a paginação, foram recuperados 209 itens, dos quais 198 atenderam aos critérios definidos. A base histórica de 89 notícias foi preservada integralmente.

### Revisão da análise exploratória

A avaliação do dashboard e os feedbacks recebidos motivaram a incorporação do gráfico de dispersão e da metodologia de priorização.

### Revisão da inteligência artificial generativa

Uma falha observada durante a avaliação do Assistente ESG motivou ajustes na configuração do LLM.

Após os ajustes, a pergunta anteriormente malsucedida foi respondida.

### Revisão da implantação

A avaliação da API motivou a implementação de respostas personalizadas de erro, timeout e controle de concorrência.

Os comportamentos foram posteriormente submetidos a testes automatizados.

Essas revisões demonstram o retorno a fases anteriores para corrigir limitações e aprimorar os resultados.

## 10. Considerações Finais

O projeto percorreu as fases de compreensão do problema, aquisição, preparação, exploração, modelagem, avaliação e implantação.

Os artefatos produzidos permitem acompanhar as decisões metodológicas, os resultados obtidos e as limitações identificadas.

A solução demonstra a integração de dados públicos, análise exploratória, modelos de linguagem, serviços HTTP e visualização interativa em um projeto de Ciência de Dados.

O apoio à tomada de decisão permanece condicionado à interpretação responsável dos indicadores e à avaliação humana.

## 11. Iteração Complementar na Aquisição Textual

<!-- Consolidacao da aquisicao textual - PB -->

A atualização final demonstra o caráter não linear
do CRISP-DM.

### Business Understanding

A ampliação da cobertura textual foi mantida
como objetivo de negócio e requisito acadêmico.

### Data Understanding

Os diagnósticos identificaram a incompatibilidade
dos seletores originais com a estrutura atual
do portal.

O Selenium permitiu examinar o conteúdo
renderizado e descobrir os endpoints de dados.

A consulta direta à API REST foi validada.

### Data Preparation

Foi desenvolvido um coletor com paginação,
controle de requisições, tratamento das datas,
seleção de notícias e validação de completude.

Dos 209 itens recuperados, 198 atenderam
aos critérios definidos.

### Modeling

A análise exploratória textual passou a considerar
a nova base e os recortes temporais selecionados.

Foram preservados o banco de provas de 30
notícias e os resultados originais dos modelos.

Não houve novo treinamento ou benchmark.

### Evaluation

Foram conferidas a completude da aquisição,
a integridade da base e a correspondência das
89 notícias históricas.

A página Notícias foi submetida a 12 verificações
complementares, todas aprovadas.

### Deployment

A base atualizada foi incorporada à FastAPI
sem alteração do contrato de dados.

A interface Streamlit passou a oferecer filtros
temporais, busca textual, distribuição mensal
e exportações CSV e TXT.

O Selenium foi separado das dependências
necessárias à execução principal.

Essa iteração demonstra a adaptação da
metodologia de aquisição a mudanças observadas
na fonte externa, preservando a rastreabilidade
e a continuidade do projeto.
