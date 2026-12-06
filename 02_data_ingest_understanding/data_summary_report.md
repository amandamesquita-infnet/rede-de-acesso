# Data Summary Report

## Visão Geral

Este documento apresenta as principais fontes de dados utilizadas no projeto **Rede de Acesso**, explicando a origem dos dados, suas principais variáveis, os procedimentos de coleta e tratamento e a forma como cada conjunto de dados é utilizado na aplicação.

O projeto utiliza dados do Censo Demográfico 2022 obtidos por meio da API SIDRA do IBGE, além de notícias do Ministério das Comunicações coletadas por Web Scraping.

A aplicação também permite que o usuário envie arquivos CSV com informações complementares sobre os municípios.

No TP3, os dados processados passaram a ser disponibilizados por meio de uma API desenvolvida com FastAPI, que é consumida pela interface Streamlit.

---

## Fontes de Dados

| Fonte | Conjunto de Dados | Abrangência | Forma de Obtenção | Uso no Projeto |
|---|---|---|---|---|
| IBGE - Censo Demográfico 2022 / SIDRA | Tabela 9936 - Domicílios particulares permanentes ocupados por existência de conexão domiciliar à Internet | 5.570 municípios brasileiros | API SIDRA | Identificar o percentual de domicílios sem conexão domiciliar à internet |
| IBGE - Censo Demográfico 2022 / SIDRA | Tabela 10295 - Rendimento domiciliar mensal per capita médio e mediano | 5.570 municípios brasileiros | API SIDRA | Representar a dimensão socioeconômica da análise |
| Ministério das Comunicações | Páginas de notícias do Ministério das Comunicações | Notícias relacionadas a telecomunicações, internet e conectividade | Web Scraping com Requests e Beautiful Soup | Acrescentar informações textuais ao projeto e analisar os termos mais frequentes nas notícias |
| Arquivo enviado pelo usuário | CSV com dados complementares | Depende do arquivo enviado | Upload pelo Streamlit | Permitir que novas informações sejam associadas aos municípios da base principal |

---

## Tipos de Dados

O projeto trabalha com dados estruturados, como os indicadores municipais do IBGE, e também com dados textuais obtidos a partir das notícias.

| Tipo de dado | Exemplos no projeto | Finalidade |
|---|---|---|
| Identificador | Código IBGE | Integrar diferentes bases de dados |
| Categórico | Município e unidade da federação | Identificar e agrupar os municípios |
| Numérico | Percentual de domicílios sem internet | Representar as limitações de acesso digital |
| Numérico | Rendimento domiciliar mediano per capita | Representar a situação socioeconômica |
| Data | Data de publicação das notícias | Identificar quando cada notícia foi publicada |
| Texto | Título e resumo das notícias | Criar análises de frequência e nuvem de palavras |
| URL | Link da notícia | Permitir acesso ao conteúdo original |
| Variável | Colunas enviadas pelo usuário | Complementar os dados existentes |

---

## Finalidade dos Dados

Os dados do IBGE são utilizados para comparar as condições de acesso à internet e renda entre os municípios brasileiros.

O percentual de domicílios sem conexão domiciliar à internet é utilizado como principal indicador de limitação de acesso digital. A renda mediana domiciliar per capita acrescenta uma dimensão socioeconômica à comparação entre os municípios.

As duas bases municipais são integradas pelo código IBGE.

As notícias coletadas por Web Scraping complementam os dados numéricos do projeto. A partir de seus títulos e resumos, a aplicação apresenta uma nuvem de palavras e os termos mais frequentes encontrados na coleta.

Além disso, o usuário pode enviar um arquivo CSV com novas informações. Para que essas informações sejam integradas à base principal, o arquivo deve conter a coluna `codigo_ibge`.

---

## Coleta dos Dados do IBGE

Foram realizadas duas coletas utilizando a API SIDRA do IBGE e dados do Censo Demográfico 2022.

### Acesso à Internet

A primeira coleta utilizou a Tabela 9936 para obter o percentual de domicílios particulares permanentes ocupados sem conexão domiciliar à internet.

A base resultante contém:

- 5.570 municípios;
- código IBGE;
- nome do município;
- percentual de domicílios sem conexão domiciliar à internet.

### Renda

A segunda coleta utilizou a Tabela 10295 para obter o rendimento nominal mediano mensal domiciliar per capita.

A base resultante contém:

- 5.570 municípios;
- código IBGE;
- nome do município;
- rendimento mediano domiciliar per capita.

### Integração dos Dados

As duas bases foram integradas por meio do código IBGE do município.

O resultado foi salvo no arquivo:

`02_data_ingest_understanding/data/dados_integrados.csv`

A base integrada contém os 5.570 municípios brasileiros e não apresenta valores ausentes nas variáveis utilizadas no projeto.

---

## Coleta por Web Scraping

A coleta textual histórica foi realizada nas páginas de notícias do **Ministério das Comunicações**, utilizando as bibliotecas `requests` e `BeautifulSoup`. A técnica definitiva da versão PB está descrita na atualização complementar ao final deste relatório.

O processo é executado pelo arquivo:

`02_data_ingest_understanding/coleta_noticias_mcom.py`

No TP3, o processo de coleta foi revisado e ampliado.

Foram utilizadas as páginas mensais de:

- outubro de 2026;
- novembro de 2026.

O script percorre a paginação de cada mês em blocos de 20 registros e encerra a coleta quando encontra uma página sem novas notícias.

Na execução realizada para o projeto foram identificadas:

- 44 notícias referentes a novembro;
- 45 notícias referentes a outubro.

A coleta histórica, realizada durante os Testes de Performance, contém **89 notícias**.

Para cada notícia são coletados os seguintes campos:

- `titulo`: título da notícia;
- `data`: data original de publicação;
- `resumo`: descrição resumida apresentada pelo portal;
- `link`: endereço da página original da notícia.

A listagem do portal apresenta informações de atualização das páginas. Para evitar que essa informação fosse confundida com a data original de publicação, o script também acessa a página individual de cada notícia e coleta a data disponibilizada no elemento correspondente à publicação.

O resultado é armazenado em:

`02_data_ingest_understanding/data/noticias_mcom.csv`

A coleta é executada separadamente da aplicação Streamlit. O arquivo processado é posteriormente disponibilizado pela FastAPI para consumo da interface.

### Avaliação do uso de Selenium

Antes da definição da técnica de coleta, foi avaliada a necessidade de utilização do Selenium.

O diagnóstico está registrado no script:

`02_data_ingest_understanding/diagnostico_scraping_mcom.py`

Os testes mostraram que os dados necessários já estavam disponíveis no HTML retornado pelo servidor e podiam ser acessados diretamente com `requests`.

Por esse motivo, a combinação `requests` + `BeautifulSoup` foi considerada suficiente para a fonte utilizada.

Na coleta histórica, o Selenium não foi incorporado porque acrescentaria uma dependência e uma camada adicional de complexidade sem necessidade técnica naquele momento. Na revisão final, foi utilizado como ferramenta de diagnóstico da nova estrutura do portal.

---

## Arquivos de Dados Gerados

Os principais conjuntos de dados processados pelo projeto são:

| Arquivo | Registros | Conteúdo | Utilização |
|---|---:|---|---|
| `acesso_internet_municipios.csv` | 5.570 | Indicador municipal de domicílios sem acesso à internet | Base do indicador de inclusão digital |
| `renda_municipios.csv` | 5.570 | Renda mediana domiciliar per capita | Dimensão socioeconômica da análise |
| `dados_integrados.csv` | 5.570 | Integração dos indicadores de internet e renda | Análises municipais, visualizações e Assistente ESG |
| `noticias_mcom_historico_tp3.csv` | 89 | Base histórica de títulos, datas, resumos e links | Preservação da coleta original |
| `noticias_mcom.csv` | 198 | Base textual atualizada | Análise textual e visualizações da versão final |
| `banco_de_provas.csv` | 30 | Notícias reais rotuladas manualmente | Avaliação dos modelos de classificação |

---

## Qualidade dos Dados Municipais

A integração das bases de acesso à internet e renda foi realizada pelo campo `codigo_ibge`.

A base final `dados_integrados.csv` contém:

- 5.570 municípios;
- código IBGE;
- município e unidade da federação;
- percentual de domicílios sem conexão domiciliar à internet;
- renda mediana domiciliar per capita.

Nas variáveis utilizadas pela aplicação, a base integrada não apresenta valores ausentes.

O código IBGE é utilizado como identificador comum entre as fontes e também permite a associação de dados complementares enviados pelo usuário.

---

## FastAPI e Disponibilização dos Dados

No TP3 foi criada uma API com FastAPI para disponibilizar os dados processados do projeto.

O arquivo principal é:

`api.py`

A API utiliza os arquivos armazenados em:

`02_data_ingest_understanding/data/`

Entre suas funcionalidades estão:

- disponibilização dos indicadores municipais;
- consulta de município por código IBGE;
- disponibilização das notícias coletadas;
- comparação entre municípios;
- processamento de textos pelo modelo local incorporado posteriormente ao projeto.

A documentação automática da API pode ser acessada, durante sua execução local, em:

`http://127.0.0.1:8000/docs`

As chamadas da interface Streamlit são centralizadas no módulo:

`src/cliente_api.py`

Essa organização separa a interface da camada responsável por disponibilizar e processar os dados.

---

## Dados Complementares

A aplicação permite o envio de arquivos CSV com informações adicionais sobre os municípios.

Para que o arquivo seja associado à base principal, ele deve possuir a coluna:

`codigo_ibge`

O código IBGE funciona como chave de integração.

A funcionalidade permite acrescentar novas variáveis para exploração na aplicação sem modificar permanentemente a base original utilizada no projeto.

---

## Utilização dos Dados na Modelagem do TP4

No TP4, os dados textuais coletados por Web Scraping passaram a ser utilizados também em uma etapa de modelagem.

Foi definida uma tarefa de classificação temática zero-shot das notícias do Ministério das Comunicações.

As categorias utilizadas foram:

- Radiodifusão;
- Conectividade e infraestrutura;
- Endereçamento e Correios;
- Inclusão e capacitação digital;
- Uso e setor de telecomunicações;
- Gestão e políticas públicas.

Para avaliar os modelos, foi criado:

`03_modeling/banco_de_provas.csv`

O banco contém **30 notícias reais**, com cinco exemplos de cada uma das seis categorias.

Os exemplos foram rotulados manualmente antes da avaliação dos modelos.

Foram comparados:

- `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`;
- `MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli`.

O modelo selecionado foi:

`MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli`

No banco de provas utilizado no projeto, esse modelo apresentou **14 acertos em 30 exemplos**, correspondendo a **46,67% de acurácia**.

Embora o resultado demonstre limitações para a tarefa, o modelo apresentou desempenho superior ao outro candidato testado e também menor tempo de inferência e menor consumo de memória da GPU.

Por esse motivo, ele foi escolhido para integração ao projeto.

A classificação é apresentada como uma **sugestão temática**, e suas pontuações não são interpretadas como probabilidade real de acerto.

---

## Utilização dos Dados no TP5

No TP5, os dados municipais integrados passaram a fornecer o contexto estruturado para um **Assistente ESG com memória conversacional**.

A funcionalidade utiliza principalmente as variáveis:

- `municipio`;
- `percentual_sem_internet`;
- `renda_mediana_per_capita`.

O usuário seleciona uma unidade da federação e a aplicação filtra os municípios correspondentes.

Antes da chamada ao modelo de linguagem, Python e Pandas calculam informações objetivas sobre a seleção realizada.

Entre os fatos calculados estão:

- quantidade de municípios;
- média do percentual de domicílios sem internet;
- mediana da renda per capita;
- município com maior percentual de domicílios sem internet;
- município com menor percentual de domicílios sem internet;
- município com maior renda mediana per capita;
- município com menor renda mediana per capita.

Esses valores são organizados em um contexto textual e fornecidos ao LLM.

O modelo de linguagem não recebe a responsabilidade de calcular esses indicadores. Sua função é interpretar os fatos previamente calculados e produzir respostas em linguagem natural.

---

## Memória Conversacional

A memória conversacional é mantida durante a sessão do usuário por meio do `st.session_state` do Streamlit.

O histórico permite realizar perguntas dependentes de interações anteriores.

Durante o teste com os dados de Rondônia, por exemplo, o usuário perguntou qual município apresentava o maior percentual de domicílios sem internet.

O Assistente ESG identificou **Vale do Anari**, com **25,43%**.

Em seguida, o usuário perguntou apenas:

> E qual é a renda dele?

O sistema manteve o contexto da interação e informou a renda mediana per capita de **R$ 808,00** para o mesmo município.

Para limitar o crescimento do conteúdo enviado à API, apenas as interações mais recentes são utilizadas como janela de memória na chamada ao LLM.

---

## Controle das Respostas do LLM

O prompt utilizado pelo Assistente ESG determina que o modelo deve utilizar exclusivamente os fatos fornecidos pela aplicação.

Entre as restrições definidas estão:

- não inventar municípios;
- não criar indicadores ou valores inexistentes;
- não alterar os resultados calculados em Python;
- não estabelecer relações causais sem suporte nos dados;
- informar quando determinada informação não estiver disponível.

Essa estratégia também foi testada.

Ao ser questionado sobre a população de Vale do Anari, variável que não fazia parte do contexto fornecido ao modelo, o assistente respondeu que o painel não possuía dados sobre essa informação.

Esse comportamento demonstra a utilização do Prompt Engineering para limitar respostas sem sustentação nos dados disponibilizados pela aplicação.

---

## Fluxo dos Dados no Projeto

O fluxo consolidado pode ser representado da seguinte maneira:

`Fontes externas → Coleta → Arquivos processados → Integração → FastAPI → Análise/Modelagem → Streamlit → Usuário`

No caso do Assistente ESG:

`dados_integrados.csv → FastAPI → Pandas → fatos calculados → Prompt + memória → Groq → resposta em linguagem natural`

No caso da análise temática:

`noticias_mcom.csv → FastAPI → modelo local → categoria sugerida → Streamlit`

Essa estrutura permite utilizar diferentes tipos de dados e técnicas dentro do mesmo ciclo de Ciência de Dados.

---

## Relação entre Fontes, Processamento e Resultado

| Fonte | Processamento | Resultado na Aplicação |
|---|---|---|
| API SIDRA — acesso à internet | Coleta, limpeza e padronização | Indicador municipal de limitação de acesso digital |
| API SIDRA — renda | Coleta, limpeza e padronização | Indicador socioeconômico municipal |
| Bases municipais integradas | Junção pelo código IBGE e análises com Pandas | Comparações, métricas, visualizações e contexto do Assistente ESG |
| Notícias do Ministério das Comunicações | Web Scraping e tratamento textual | Página de notícias, análise de termos e dados para modelagem |
| Notícias rotuladas | Avaliação de modelos zero-shot | Escolha do modelo local utilizado pela aplicação |
| Histórico da conversa | Armazenamento temporário em `st.session_state` | Memória conversacional do Assistente ESG |
| Fatos calculados pela aplicação | Estruturação no prompt | Respostas contextualizadas do LLM |

---

## Considerações sobre os Dados

Os dados municipais utilizados são provenientes do Censo Demográfico 2022 e representam o período e as definições das tabelas selecionadas do IBGE.

Portanto, os resultados não devem ser interpretados como medidas em tempo real da situação dos municípios.

A associação entre acesso à internet e renda possui caráter descritivo e comparativo.

A presença de diferenças entre os indicadores não permite concluir, isoladamente, que uma variável seja causa da outra.

As notícias coletadas representam apenas o conteúdo disponível nas páginas e períodos selecionados do Ministério das Comunicações.

O banco de provas utilizado para avaliação do modelo local possui somente 30 exemplos e não representa todas as possibilidades temáticas existentes.

Da mesma forma, o Assistente ESG possui acesso somente aos fatos fornecidos pela aplicação. Perguntas que dependam de outras variáveis ou de fontes externas não podem ser respondidas com base no contexto atual.

---

## Papel dos Dados no Ciclo Completo de Ciência de Dados

A evolução do projeto demonstra a utilização dos dados em diferentes etapas:

1. **Obtenção:** API SIDRA e Web Scraping.
2. **Preparação:** limpeza, conversão de tipos e padronização.
3. **Integração:** associação das bases municipais pelo código IBGE.
4. **Exploração:** filtros, métricas, comparações e visualizações.
5. **Modelagem:** classificação temática de textos com modelo local.
6. **IA generativa:** interpretação dos indicadores com Prompt Engineering e memória conversacional.
7. **Apresentação:** dashboard Streamlit integrado à FastAPI.

Dessa forma, os dados coletados não são utilizados apenas para exibição. Eles percorrem todo o fluxo da aplicação e servem de base tanto para as análises quantitativas quanto para as funcionalidades de Inteligência Artificial.



---

## Atualizações para o Projeto de Bloco

Data da revisão: 06/12/2026.

### Diagnóstico da base municipal integrada

Foi realizado um novo diagnóstico do arquivo:

`02_data_ingest_understanding/data/dados_integrados.csv`

| Característica | Resultado |
|---|---:|
| Registros | 5.570 |
| Variáveis | 4 |
| Valores ausentes em codigo_ibge | 0 |
| Valores ausentes em municipio | 0 |
| Valores ausentes em percentual_sem_internet | 0 |
| Valores ausentes em renda_mediana_per_capita | 0 |
| Registros válidos na análise de prioridades | 5.570 |
| Registros excluídos da análise | 0 |

A função de análise também verifica a unicidade dos códigos IBGE, a presença de valores finitos, o intervalo percentual entre zero e cem e a existência de valores não negativos de renda.

A execução com a base nacional foi concluída sem identificação de duplicidades entre os registros válidos.

### Dicionário das variáveis principais

| Variável | Natureza | Unidade | Origem |
|---|---|---|---|
| codigo_ibge | Identificador municipal | Código de sete dígitos | IBGE |
| municipio | Identificação territorial | Nome e sigla da UF | IBGE |
| percentual_sem_internet | Quantitativa | Percentual de domicílios | SIDRA, tabela 9936 |
| renda_mediana_per_capita | Quantitativa | Reais | SIDRA, tabela 10295 |

O código IBGE é tratado como identificador textual durante a integração e disponibilização pela API, embora possa ser inferido como inteiro na leitura automática do CSV.

### Variáveis derivadas

Durante a execução da aplicação são produzidas variáveis auxiliares.

| Variável | Descrição |
|---|---|
| uf | Sigla da unidade da federação extraída do campo municipio |
| municipio_nome | Nome do município sem a sigla da UF |
| prioridade | Classificação exploratória por renda e exclusão digital |
| selecionado | Indicador visual do município escolhido pelo usuário |

Essas variáveis são produzidas durante a análise, sem modificar permanentemente a base integrada.

### Análise exploratória

Na versão final foi incorporada uma visualização conjunta dos indicadores municipais por meio de um gráfico de dispersão interativo.

O gráfico apresenta a renda mediana per capita no eixo horizontal e o percentual de domicílios sem internet no eixo vertical.

Cada ponto representa um município.

As linhas de referência correspondem às medianas calculadas para o recorte selecionado.

A visualização permite identificar diferentes combinações de renda e exclusão digital, sem estabelecer relações causais.

### Metodologia de priorização

A função `analisar_prioridades`, disponível em `src/analise_indicadores.py`, realiza os seguintes procedimentos:

1. Conversão dos indicadores para valores numéricos.
2. Identificação e exclusão de valores inválidos.
3. Verificação de duplicidades nos códigos IBGE.
4. Cálculo das medianas municipais.
5. Aplicação do critério de prioridade potencial.

São classificados como potencialmente prioritários os municípios com percentual sem internet estritamente superior à mediana do recorte e renda mediana per capita estritamente inferior à mediana das rendas medianas municipais.

Municípios com valores iguais às referências não são classificados como prioritários.

### Resultados observados

| Indicador | Brasil | Rondônia |
|---|---:|---:|
| Registros válidos | 5.570 | 52 |
| Mediana municipal sem internet | 19,015% | 12,57% |
| Mediana das rendas medianas municipais | R$ 900,00 | R$ 902,00 |
| Prioridade potencial | 2.142 | 19 |
| Demais municípios | 3.428 | 33 |
| Proporção de prioritários | 38,46% | 36,54% |

Os cinco municípios prioritários de Rondônia com maiores percentuais de domicílios sem internet são:

| Município | Domicílios sem internet | Renda mediana per capita |
|---|---:|---:|
| Vale do Anari | 25,43% | R$ 808,00 |
| Governador Jorge Teixeira | 22,10% | R$ 704,00 |
| Candeias do Jamari | 21,24% | R$ 680,00 |
| Seringueiras | 18,94% | R$ 742,40 |
| Cujubim | 18,29% | R$ 800,00 |

Os resultados foram calculados utilizando a base integrada do projeto.

A prioridade é relativa ao recorte selecionado. As classificações estadual e nacional não devem ser consideradas equivalentes.

### Precisão na interpretação dos indicadores agregados

A média dos percentuais municipais sem internet é uma média aritmética não ponderada.

Ela não representa necessariamente o percentual de domicílios sem internet no conjunto da população estadual.

Da mesma forma, a mediana das rendas medianas municipais não corresponde necessariamente à renda mediana da população da UF.

Essas distinções foram incorporadas ao contexto factual do Assistente ESG.

### Revisão da qualidade da base de notícias

A base histórica foi novamente diagnosticada em 06/12/2026.

| Característica | Resultado |
|---|---:|
| Notícias | 89 |
| Variáveis | 4 |
| Valores ausentes | 0 |
| Links duplicados | 0 |
| Data mais recente observada | 16/11/2026 |

Os registros correspondem ao recorte de outubro e novembro de 2026.

A base histórica permanece preservada.

### Diagnóstico da mudança na fonte externa

Durante a tentativa de ampliação da coleta, foram investigadas as páginas mensais de setembro, outubro, novembro e dezembro de 2026.

| Página | Status HTTP | Tamanho do HTML | Notícias extraídas pelos seletores anteriores |
|---|---:|---:|---:|
| Setembro | 200 | 490.211 bytes | 0 |
| Outubro | 200 | 489.378 bytes | 0 |
| Novembro | 200 | 496.213 bytes | 0 |
| Dezembro | 200 | 399.317 bytes | 0 |

As requisições retornaram documentos HTML, mas os elementos utilizados pelo coletor original não estavam presentes.

Uma investigação adicional da página de novembro apresentou:

- Nenhum elemento article.
- Nenhum elemento article.entry.
- Nenhum elemento span.summary.
- Nenhum elemento p.description.
- Um elemento com a classe listing.
- Presença de classes associadas a uma estrutura visual diferente da anteriormente utilizada.

A investigação de links por meio de seletores mais abrangentes também não encontrou registros que correspondessem aos critérios estabelecidos.

### Avaliação de técnica alternativa

Foi desenvolvido um diagnóstico para investigar a possibilidade de obtenção de dados por uma API REST.

A execução foi interrompida por uma resposta HTTP 404 durante a consulta ao robots.txt, antes de testar os endpoints candidatos.

Portanto, não foi possível confirmar a disponibilidade ou indisponibilidade da API externa.

Os diagnósticos iniciais não permitiram determinar a necessidade de Selenium. A investigação complementar confirmou sua utilidade para identificar o conteúdo renderizado e descobrir a API externa, mas demonstrou que a coleta definitiva pode ocorrer sem navegador.

### Decisão sobre a aquisição textual

A combinação Requests e BeautifulSoup foi suficiente para produzir a base histórica original.

Entretanto, os resultados da investigação final demonstram que a reprodução da coleta atual exige adaptação técnica.

Na primeira rodada, foi decidido preservar as 89 notícias anteriormente coletadas e documentar a limitação. A investigação complementar descrita ao final deste relatório permitiu superar essa dificuldade.

Nenhum arquivo CSV foi substituído durante os diagnósticos.

Essa ocorrência evidencia a necessidade de manutenção contínua em processos de aquisição dependentes de fontes externas.

### Atualização do fluxo do Assistente ESG

A versão final passou a reutilizar a função de priorização territorial empregada na Análise Municipal.

O contexto factual inclui as medianas municipais, a quantidade de municípios prioritários, sua proporção e até cinco exemplos de municípios prioritários.

O envio de exemplos selecionados limita o volume de informações encaminhadas ao LLM.

Consequentemente, o assistente não possui acesso integral aos indicadores individuais de todos os municípios da UF.

O histórico enviado à API contém até três interações anteriores completas e a pergunta atual.

Os dados públicos consultados pelo assistente podem permanecer em cache durante cinco minutos.

A memória conversacional permanece associada à sessão e não integra esse cache.

### Dados complementares

A versão final incorpora validações adicionais para o upload de dados municipais:

- Presença do identificador codigo_ibge.
- Formato de sete dígitos.
- Unicidade dos códigos enviados.
- Correspondência com os códigos existentes na base oficial.
- Proteção contra sobrescrita das variáveis oficiais.
- Validação da cardinalidade da integração.

Os dados enviados são inicialmente tratados como texto, permanecem associados à sessão e não alteram permanentemente a base principal.

A validação funcional dessas alterações integra os testes finais da aplicação.

### Limitações consolidadas

Os indicadores municipais representam o Censo Demográfico 2022.

A análise territorial é descritiva, não causal.

A classificação de prioridades é relativa e não constitui metodologia oficial de alocação de recursos.

A base textual representa apenas as publicações institucionais coletadas no período selecionado.

A atualização das notícias depende da adaptação do processo de aquisição à estrutura atual da fonte.

O modelo local apresenta limitações de desempenho observadas no banco de provas.

O Assistente ESG utiliza um conjunto limitado de fatos e pode produzir interpretações imprecisas, mesmo quando os indicadores fornecidos estão corretos.

### Considerações finais

A evolução do projeto demonstra a utilização dos dados ao longo do ciclo de Ciência de Dados, desde a aquisição até a disponibilização dos resultados e sua interpretação.

- Os dados municipais sustentam a análise exploratória, a priorização territorial e o contexto do Assistente ESG.
- Os dados textuais sustentam as visualizações de notícias e o banco de provas utilizado na avaliação dos modelos de classificação.

A preservação das fontes e das evidências de avaliação contribui para a transparência e a reprodutibilidade do projeto.

## Atualização Final da Base Textual — 06/12/2026

<!-- Consolidacao da aquisicao textual - PB -->

### 1. Contexto da investigação

A coleta original compreendia 89 notícias de outubro
e novembro de 2026.

Os diagnósticos realizados na revisão final identificaram
que os seletores empregados anteriormente deixaram
de localizar os conteúdos.

Quatro páginas mensais retornaram HTTP 200, mas não
apresentaram os elementos esperados pelo coletor
histórico.

Esses resultados motivaram uma investigação adicional
com navegador automatizado.

### 2. Diagnóstico com Selenium

O Selenium 4.54.0 foi utilizado com Chrome para
examinar o HTML renderizado e as requisições HTTP
realizadas durante o carregamento da página.

| Indicador | Requests | Selenium |
|---|---:|---:|
| Tamanho do HTML de novembro | 496.213 bytes | 522.942 bytes |
| Elementos article.entry | 0 | 0 |
| Elementos span.summary | 0 | 0 |
| Links candidatos de notícias | 0 | 24 |

A investigação revelou requisições a endpoints com
respostas estruturadas em JSON.

Entre os endereços identificados estavam o endpoint
mensal e o endpoint @querystring-search.

### 3. Validação da aquisição por API

A consulta direta ao endpoint mensal foi reproduzida
com Requests, utilizando requisição GET.

Foram obtidas respostas HTTP 200 em formato
application/json, sem credenciais ou cookies do navegador.

O endpoint mensal apresentava os campos necessários
à reconstrução da base textual.

| Campo externo | Variável final | Tratamento |
|---|---|---|
| title | titulo | Remoção de espaços externos |
| description | resumo | Remoção de espaços externos |
| effective | data | Conversão para America/Sao_Paulo e DD/MM/AAAA |
| @id | link | Validação de domínio e recorte |
| @type | Auxiliar | Seleção de News Item |
| items_total | Controle | Verificação de completude |
| batching.next | Controle | Paginação |

Os campos auxiliares não são armazenados na base
final de quatro variáveis.

### 4. Correção da paginação

A primeira tentativa de coleta foi interrompida porque
a API retornava referências de paginação com a URL
pública da página, sem o segmento ++api++.

Foi desenvolvido um diagnóstico específico para
examinar os endereços retornados.

A correção consistiu em validar o domínio e o caminho
mensal antes de reconstruir a URL REST, preservando
os parâmetros de paginação retornados pela fonte.

Após a correção, os quatro meses foram coletados.

### 5. Resultado da aquisição

| Mês | Páginas | Total da API | Recuperados | Válidos | Excluídos |
|---|---:|---:|---:|---:|---:|
| Setembro | 2 | 33 | 33 | 23 | 10 |
| Outubro | 2 | 45 | 45 | 45 | 0 |
| Novembro | 5 | 106 | 106 | 105 | 1 |
| Dezembro | 1 | 25 | 25 | 25 | 0 |
| Total | 10 | 209 | 209 | 198 | 11 |

A recuperação correspondeu a 100% dos itens
informados pela API durante a execução.

A proporção aproveitada após os critérios de
tratamento foi de 94,74%.

### 6. Critérios de exclusão

| Motivo | Registros |
|---|---:|
| Data efetiva fora do mês consultado | 9 |
| Tipo diferente de News Item | 2 |
| Total | 11 |

Os registros com datas fora do mês não são
necessariamente inválidos na origem.

A exclusão decorre do critério temporal definido para
a construção da base do projeto.

### 7. Qualidade da base final

| Verificação | Resultado |
|---|---|
| Dimensões | 198 linhas e 4 colunas |
| Valores ausentes | 0 |
| Campos vazios | 0 |
| Links duplicados | 0 |
| Data mínima | 01/09/2026 |
| Data máxima | 04/12/2026 |
| Codificação | UTF-8 com BOM |
| Formato das datas | DD/MM/AAAA |

A validação foi repetida antes da substituição da
base utilizada pela FastAPI.

### 8. Comparação com a coleta histórica

| Verificação | Resultado |
|---|---:|
| Notícias históricas | 89 |
| Notícias atuais | 198 |
| Links coincidentes | 89 |
| Links adicionais | 109 |
| Links históricos não recuperados | 0 |
| Divergências de datas nos links coincidentes | 0 |

A base cresceu 122,47% em relação à versão histórica.

A correspondência das 89 datas fornece sustentação
empírica à utilização do campo effective como
referência temporal das notícias neste projeto.

Essa validação não implica que os títulos ou resumos
das duas versões sejam necessariamente idênticos.

### 9. Arquivos de dados

| Arquivo | Registros | Finalidade |
|---|---:|---|
| noticias_mcom_historico_tp3.csv | 89 | Preservação da coleta original |
| noticias_mcom_api.csv | 198 | Resultado da nova aquisição |
| noticias_mcom.csv | 198 | Base utilizada pela FastAPI |

O banco de provas de 30 notícias utilizado na
modelagem foi preservado sem alterações.

### 10. Cuidados na aquisição

O novo coletor verifica o robots.txt, estabelece
intervalo mínimo de um segundo entre consultas,
utiliza timeout, valida o domínio e interrompe a
execução diante de restrições ou inconsistências.

A coleta foi realizada sem autenticação e sem
contornar controles de acesso.

A disponibilidade futura da fonte permanece sujeita
a alterações institucionais e tecnológicas.

O acesso indicado como permitido pelo robots.txt
não substitui a observância das condições de uso
e dos direitos aplicáveis ao conteúdo.

### 11. Integração e utilização analítica

A estrutura das quatro colunas foi preservada,
permitindo a atualização da base sem alteração
do contrato da FastAPI.

O endpoint GET /noticias retornou HTTP 200
e disponibilizou os 198 registros.

A página Notícias utiliza filtros temporais,
busca nos títulos e resumos, distribuição mensal,
nuvem de palavras, frequência de termos e
exportação em CSV e TXT.

### 12. Limitações remanescentes

A coleta corresponde a um recorte temporal
delimitado, com dezembro representado parcialmente.

A quantidade de notícias não constitui indicador
direto de investimentos, resultados ou impacto de
políticas públicas.

A base apresenta conteúdo institucional e não
representa toda a cobertura jornalística brasileira.

A análise textual utiliza títulos e resumos,
sem lematização ou classificação automática
de toda a base ampliada.

### 13. Artefatos relacionados

- [Coletor histórico](coleta_noticias_mcom.py)
- [Diagnóstico de HTML](investigar_html_mcom.py)
- [Diagnóstico Selenium](diagnostico_selenium_mcom.py)
- [Validação da API](validar_api_mcom.py)
- [Diagnóstico da paginação](diagnostico_paginacao_mcom.py)
- [Novo coletor](coleta_noticias_mcom_api.py)
- [Base histórica](data/noticias_mcom_historico_tp3.csv)
- [Base atual](data/noticias_mcom.csv)
