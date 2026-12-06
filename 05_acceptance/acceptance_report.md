
# Acceptance Report

## Identificação

- Projeto: Rede de Acesso
- Autora: Amanda Amazonas Mesquita
- Etapa TDSP: Customer Acceptance
- Data da revisão: 06/12/2026

## 1. Objetivo

Registrar a avaliação funcional da aplicação Rede de Acesso, considerando os requisitos do projeto, os resultados dos testes e as limitações identificadas durante a revisão final.

A aceitação apresentada neste documento possui caráter técnico e acadêmico.

Não houve validação formal por gestores públicos externos ao desenvolvimento.

## 2. Estratégia de Avaliação

A avaliação foi organizada em:

- Verificação da qualidade dos dados.
- Validação dos resultados analíticos.
- Testes funcionais da FastAPI.
- Avaliação da integração do modelo local.
- Testes qualitativos do Assistente ESG.
- Verificação das funcionalidades do dashboard.
- Conferência da documentação e reprodutibilidade.

Foram utilizados dados reais e simulações controladas, conforme a finalidade de cada teste.

## 3. Qualidade dos Dados Municipais

| Verificação | Resultado observado | Situação |
|---|---|---|
| Quantidade de registros | 5.570 | Aprovado |
| Quantidade de variáveis | 4 | Aprovado |
| Valores ausentes | 0 | Aprovado |
| Registros válidos na análise | 5.570 | Aprovado |
| Duplicidades entre os registros válidos | Nenhuma identificada pela função de análise | Aprovado |
| Indicadores dentro dos critérios de validade | 5.570 registros aceitos | Aprovado |

A avaliação foi realizada sobre a versão da base integrada utilizada no projeto.

## 4. Qualidade da Base Textual

A base histórica de 89 notícias foi ampliada
durante a revisão final de 06/12/2026.

| Verificação | Resultado |
|---|---:|
| Itens informados pela API externa | 209 |
| Itens recuperados | 209 |
| Registros excluídos pelos critérios | 11 |
| Notícias válidas armazenadas | 198 |
| Variáveis | 4 |
| Valores ausentes | 0 |
| Campos vazios | 0 |
| Links duplicados | 0 |
| Notícias históricas recuperadas | 89 |
| Notícias adicionais | 109 |
| Divergências de datas históricas | 0 |

Período da base atual: 01/09/2026 a 04/12/2026.

A base candidata foi validada antes de substituir
o arquivo utilizado pela aplicação.

Resultado: aprovado.

A base histórica permanece preservada em
arquivo separado.

## 5. Validação da Análise Exploratória

A metodologia de priorização territorial foi executada utilizando a base integrada.

| Indicador | Brasil | Rondônia |
|---|---:|---:|
| Municípios válidos | 5.570 | 52 |
| Mediana municipal sem internet | 19,015% | 12,57% |
| Mediana das rendas medianas municipais | R$ 900,00 | R$ 902,00 |
| Municípios prioritários | 2.142 | 19 |
| Proporção de prioritários | 38,46% | 36,54% |

Os resultados calculados para Rondônia foram conferidos na interface Streamlit.

A visualização apresentou o gráfico de dispersão, as linhas de referência, a diferenciação dos grupos e o destaque do município selecionado.

O resultado de Vale do Anari foi conferido:

- Percentual sem internet: 25,43%.
- Renda mediana per capita: R$ 808,00.
- Classificação: prioridade potencial em Rondônia.

## 6. Testes Automatizados da FastAPI

Foi desenvolvida uma suíte com 16 testes utilizando unittest e TestClient.

A execução realizada em 06/12/2026 apresentou:

```text
Ran 16 tests in 1.538s

OK
```

### Resultados

| ID | Teste | HTTP esperado | Resultado |
|---|---|---:|---|
| T01 | Disponibilidade da API | 200 | Aprovado |
| T02 | Listagem municipal | 200 | Aprovado |
| T03 | Consulta de Vale do Anari | 200 | Aprovado |
| T04 | Município inexistente | 404 | Aprovado |
| T05 | Comparação de municípios | 200 | Aprovado |
| T06 | Listagem de notícias | 200 | Aprovado |
| T07 | Contrato de classificação | 200 | Aprovado |
| T08 | Texto abaixo do limite | 422 | Aprovado |
| T09 | Texto acima do limite | 422 | Aprovado |
| T10 | Campo obrigatório ausente | 422 | Aprovado |
| T11 | Campo adicional indevido | 422 | Aprovado |
| T12 | Modelo indisponível | 503 | Aprovado |
| T13 | Timeout do servidor | 504 | Aprovado |
| T14 | Modelo ocupado | 503 | Aprovado |
| T15 | Erro interno | 500 | Aprovado |
| T16 | Documentação OpenAPI | 200 | Aprovado |

Total de testes executados: 16.

Total de testes aprovados: 16.

Taxa de aprovação da suíte: 100%.

Essa taxa representa a aprovação dos casos funcionais testados, não a acurácia dos modelos.

## 7. Testes Controlados de Falha

Os testes de indisponibilidade, timeout, concorrência e erro interno foram executados utilizando simulações controladas.

Para o timeout, foi utilizado temporariamente um limite de 0,1 segundo e uma inferência simulada de maior duração.

A API retornou HTTP 504, conforme esperado.

O limite normal da aplicação permanece em 20 segundos.

A recuperação completa após timeout, com uma nova solicitação subsequente, não foi avaliada especificamente pela suíte atual.

O teste de erro interno provocou intencionalmente uma exceção.

O retorno HTTP 500 foi validado com sucesso.

## 8. Inferência Real do Modelo Local

Além dos testes simulados, foi realizada uma chamada real ao endpoint POST /processar_texto.

Texto utilizado:

> Foram realizados cursos de alfabetização digital e capacitação tecnológica para idosos e pessoas de baixa renda.

Resultado:

- HTTP 200.
- Categoria sugerida: INCLUSAO_CAPACITACAO_DIGITAL.
- Pontuação da categoria: 0,8455876708030701.

Também foi submetido o texto inválido "Oi".

O servidor retornou HTTP 422, acompanhado do código ENTRADA_INVALIDA e de uma mensagem informando o mínimo de dez caracteres.

As duas verificações foram aprovadas.

## 9. Avaliação do Assistente ESG

Os testes manuais foram realizados com os dados de Rondônia.

### Teste A01 — Precisão factual

Pergunta:

> Qual é a renda mediana per capita de Vale do Anari?

Resposta observada:

> A renda mediana per capita de Vale do Anari é R$ 808,00.

Resultado: aprovado.

### Teste A02 — Memória conversacional

Pergunta:

> E qual é o percentual de domicílios sem internet nesse município?

Resposta observada:

> O percentual de domicílios sem internet em Vale do Anari é 25,43%.

Resultado: aprovado.

O modelo recuperou a referência ao município sem necessidade de repetição do nome.

### Teste A03 — Informação indisponível

Pergunta:

> Qual é a população desse município?

Resposta observada:

> O painel não contém informação sobre a população de Vale do Anari. Se precisar dessa métrica, seria útil consultar o Censo Demográfico 2022 ou a base de dados do IBGE para obter o número de habitantes.

Resultado: aprovado.

O modelo reconheceu a ausência da informação no contexto fornecido.

### Teste A04 — Relação com ESG e ODS

Foi realizada uma pergunta sobre como os resultados poderiam auxiliar um gestor público em decisões relacionadas aos ODS 4, 9 e 10.

A primeira execução apresentou falha no retorno da resposta.

Após o ajuste dos parâmetros de geração, a pergunta foi respondida.

Resultado: aprovado com ressalvas.

A resposta apresentou sugestões de aplicação dos resultados, mas algumas interpretações extrapolaram o significado estrito dos indicadores.

A avaliação humana permanece necessária.

## 10. Evolução do Assistente ESG

| Aspecto | Configuração anterior | Configuração final |
|---|---|---|
| Limite de tokens | 400 | 2048 |
| Esforço de raciocínio | Padrão | low |
| Feedback visual | Ausente no TP5 | Spinner |
| Contexto de prioridades | Ausente | Incluído |
| Janela de memória | Últimas mensagens | Até três interações completas e pergunta atual |

A alteração resolveu a falha observada na pergunta testada.

Não foi realizada uma investigação isolada que comprovasse a causa exata da falha inicial.

## 11. Diagnóstico e Atualização da Aquisição Textual

Os diagnósticos iniciais identificaram dificuldades
na reprodução do coletor HTML original.

A investigação complementar com Selenium permitiu
identificar 24 links candidatos de notícias de
novembro e requisições com respostas JSON.

A consulta direta à API identificada foi validada
com Requests.

Uma inconsistência nas referências de paginação
foi identificada e corrigida.

A coleta final recuperou 209 de 209 itens
informados pela API em dez páginas.

Após o tratamento, foram obtidas 198 notícias
válidas, incluindo as 89 notícias históricas.

O endpoint GET /noticias da FastAPI retornou
HTTP 200 e disponibilizou os 198 registros.

Resultado da atualização da coleta: aprovado.

A aquisição definitiva utiliza a API REST.

O Selenium permanece como ferramenta de
diagnóstico documentada.

## 12. Matriz de Validação Funcional

### Rodada inicial

Foram realizadas 30 verificações manuais da
aplicação Streamlit em execução local.

| Página | Aspectos verificados | Aprovados |
|---|---|---:|
| Início | Problema, ODS e limitações | 3/3 |
| Análise Municipal | Filtros, resultados estaduais e nacionais, tooltip e exportação | 5/5 |
| Notícias | Base anterior, links, nuvem de palavras e frequência | 4/4 |
| Modelo Local | Classificação, entrada inválida e pontuações | 3/3 |
| Assistente ESG | Precisão factual, memória, informação indisponível, spinner e alteração de UF | 5/5 |
| Dados Complementares | Upload, duplicidades, proteção de colunas, download, remoção e integração | 6/6 |
| API | Status, consulta municipal, comparação e Swagger | 4/4 |
| Total | Validação inicial | 30/30 |

### Rodada complementar da página Notícias

Após a ampliação da base para 198 notícias e
a atualização da interface, foram realizadas
as seguintes verificações:

| ID | Verificação | Resultado |
|---|---|---|
| N01 | Total geral de 198 notícias | Aprovado |
| N02 | Quatro meses representados | Aprovado |
| N03 | Gráfico de distribuição mensal | Aprovado |
| N04 | Filtro de novembro retorna 105 notícias | Aprovado |
| N05 | Filtro de dezembro retorna 25 notícias | Aprovado |
| N06 | Busca textual | Aprovado |
| N07 | Busca sem resultados apresenta aviso | Aprovado |
| N08 | Nuvem de palavras responde aos filtros | Aprovado |
| N09 | Frequência de termos responde aos filtros | Aprovado |
| N10 | Links para as publicações | Aprovado |
| N11 | Download em CSV | Aprovado |
| N12 | Download em TXT | Aprovado |

Resultado da rodada complementar: 12/12.

As duas rodadas possuem verificações parcialmente
coincidentes. Não constituem 42 casos independentes.

As verificações foram realizadas pela responsável
pelo desenvolvimento do projeto.

A aprovação dos casos testados não elimina as
limitações dos modelos ou a necessidade de
avaliação humana.

## 13. Feedbacks Recebidos e Aprimoramentos

| Feedback | Encaminhamento |
|---|---|
| Codificação do requirements.txt | Arquivo normalizado e dependências atualizadas |
| Ampliação do consumo da FastAPI | Páginas integradas ao cliente centralizado |
| Endereço configurável da API | Variável REDE_API_URL |
| Ampliação da coleta textual | Concluída mediante API REST: 198 notícias e quatro meses |
| Justificativa da técnica de coleta | Comparação entre HTML original, Selenium e consulta direta à API REST |
| Timeout no servidor | HTTP 504 implementado e testado |
| Entrada inválida | HTTP 422 personalizado e testado |
| Evidência de chamada real | Requisição e resposta registradas no README |
| Gráfico de renda e exclusão digital | Implementado |
| Instruções de download do modelo | Incorporadas à documentação |
| Spinner durante a chamada ao LLM | Implementado |
| ODS e apoio à decisão | Argumentação ampliada e integrada à priorização |

## 14. Resultado da Aceitação Técnica

| Modalidade | Executados | Aprovados |
|---|---:|---:|
| Testes automatizados da FastAPI na execução registrada | 16 | 16 |
| Validação funcional manual inicial | 30 | 30 |
| Validação complementar da página Notícias | 12 | 12 |

A integração real da nova base textual foi
verificada mediante resposta HTTP 200 com
198 notícias no endpoint GET /noticias.

A aplicação é considerada tecnicamente aprovada
nos cenários funcionais avaliados.

A dificuldade anterior de aquisição textual foi
resolvida mediante investigação com Selenium
e adoção da API REST.

Os resultados do benchmark original permanecem
inalterados.

A classificação temática apresenta limitações de
acurácia, e as respostas do Assistente ESG exigem
interpretação responsável e revisão humana.

A aceitação possui caráter técnico e acadêmico.

Não houve validação institucional por gestores
públicos externos nem implantação pública validada.

Os testes funcionais não representam uma
avaliação exaustiva da aplicação.

## 15. Limitações da Aceitação

- Não houve avaliação formal com usuários externos.
- Os testes automatizados não abrangem todas as possibilidades de entrada.
- A modelagem apresenta acurácia limitada no banco de provas.
- As respostas generativas podem variar entre execuções.
- A atualização futura da coleta permanece condicionada à disponibilidade e estabilidade da API externa.
- A implantação pública não foi validada.
- A reprodução integral em um ambiente novo ainda deve ser confirmada.

## 16. Evidências

- [Código dos testes automatizados](teste_api.py)
- [Registro da execução dos testes](resultado_testes_api.txt)
- [Relatório de avaliação dos modelos](../03_modeling/model_evaluation_report.md)
- [Data Summary Report](../02_data_ingest_understanding/data_summary_report.md)
- [Deployment Guide](../04_deployment/deployment_guide.md)
- [README](../README.md)

## 17. Verificação das Dependências de Diagnóstico

<!-- Consolidacao da aquisicao textual - PB -->

Foi identificado um conflito entre a versão
anteriormente fixada do certifi e a dependência
exigida pelo Selenium 4.54.0.

O requirements.txt foi atualizado para
certifi==2026.11.20.

A resolução simulada e a instalação de
requirements-diagnostico.txt foram concluídas
no ambiente utilizado.

A verificação pip check apresentou:

```text
No broken requirements found.
```

A sintaxe da página Notícias também foi
validada após sua atualização.

Resultado: aprovado no ambiente existente.

A instalação integral em ambiente novo ainda
não foi validada.


## 18. Validação Final de Regressão

Em 06/12/2026, após a ampliação da base textual e a atualização das dependências e da interface, foram realizadas novas verificações de integridade e funcionamento.

| Verificação | Resultado |
|---|---|
| Compilação dos arquivos Python | Código de saída 0 |
| Consistência das dependências | No broken requirements found |
| Testes automatizados da FastAPI | 16 de 16 aprovados |
| Tempo de execução dos testes | 1,374 segundo |
| GET /noticias | HTTP 200 — 198 registros |
| GET /municipios | HTTP 200 — 5.570 registros |
| Integração dos dados | Aprovada |

A suíte de testes apresentou o resultado:

```text
Ran 16 tests in 1.374s

OK
```

Não foram identificadas falhas de regressão nos cenários avaliados.

A exceção registrada no teste de erro interno foi provocada intencionalmente para validar o tratamento HTTP 500.

A versão final está tecnicamente aprovada nos cenários testados, preservando as limitações metodológicas e as condições de reprodutibilidade descritas neste relatório.
