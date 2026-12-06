
# Model Evaluation Report

## Identificação

- Projeto: Rede de Acesso
- Autora: Amanda Amazonas Mesquita
- Etapa TDSP: Modeling
- Revisão final: 06/12/2026

## 1. Objetivo da Modelagem

A etapa de modelagem do projeto contempla duas aplicações distintas de inteligência artificial:

1. Classificação temática zero-shot de textos com um modelo executado localmente.
2. Interpretação de indicadores municipais por meio de um LLM com memória conversacional.

As funcionalidades possuem objetivos e critérios de avaliação diferentes.

A classificação temática organiza informações textuais relacionadas ao setor de comunicações.

O Assistente ESG facilita a interpretação dos indicadores municipais e a exploração dos resultados em linguagem natural.

Nenhuma dessas funcionalidades substitui os cálculos estatísticos realizados em Python ou a avaliação humana.

## 2. Classificação Temática Zero-Shot

A tarefa consiste em sugerir uma categoria para um texto relacionado ao contexto do projeto.

As categorias estabelecidas são:

- RADIODIFUSAO
- CONECTIVIDADE_INFRAESTRUTURA
- ENDERECAMENTO_CORREIOS
- INCLUSAO_CAPACITACAO_DIGITAL
- USO_E_SETOR_DE_TELECOMUNICACOES
- GESTAO_POLITICAS_PUBLICAS

A abordagem zero-shot permite realizar a classificação sem treinamento supervisionado específico com os dados do projeto.

## 3. Banco de Provas

Foi construído um banco de provas com 30 notícias reais coletadas do Ministério das Comunicações.

Os exemplos foram rotulados manualmente antes da avaliação dos modelos.

Cada uma das seis categorias possui cinco exemplos.

| Categoria | Exemplos |
|---|---:|
| Radiodifusão | 5 |
| Conectividade e infraestrutura | 5 |
| Endereçamento e Correios | 5 |
| Inclusão e capacitação digital | 5 |
| Uso e setor de telecomunicações | 5 |
| Gestão e políticas públicas | 5 |
| Total | 30 |

Arquivo:

[banco_de_provas.csv](banco_de_provas.csv)

O conjunto foi utilizado para comparar os candidatos em condições equivalentes.

Não houve treinamento ou ajuste fino dos modelos utilizando esse banco.

## 4. Modelos Avaliados

### Modelo 1

MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7

### Modelo 2

MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli

Os modelos foram avaliados considerando:

- Acurácia no banco de provas.
- Desempenho por categoria.
- Tempo de carregamento.
- Tempo total e médio de inferência.
- Pico de utilização de memória CUDA.
- Acessibilidade e possibilidade de execução local.

## 5. Ambiente do Benchmark Original

Os testes comparativos do TP4 foram realizados em:

- CPU Intel Core i5-12450HX.
- Memória RAM de 31,73 GB.
- GPU NVIDIA GeForce RTX 3050 Laptop.
- 6 GB de memória de GPU.
- PyTorch 2.11.0+cu128.
- CUDA disponível.

Os dois candidatos foram submetidos ao mesmo conjunto de exemplos, categorias e texto de hipótese.

O primeiro download dos pesos não foi considerado no tempo de carregamento local.

## 6. Resultados Comparativos

| Métrica | Modelo 1 | Modelo 2 |
|---|---:|---:|
| Acertos | 8/30 | 14/30 |
| Acurácia | 26,67% | 46,67% |
| Tempo de carregamento | 3,67 s | 3,85 s |
| Tempo total de inferência | 7,37 s | 2,04 s |
| Tempo médio por notícia | 0,25 s | 0,07 s |
| Pico de memória CUDA | 556,00 MB | 418,71 MB |

O Modelo 2 apresentou:

- Seis acertos adicionais.
- Ganho de 20 pontos percentuais de acurácia.
- Redução aproximada de 72,3% no tempo total de inferência.
- Redução aproximada de 24,7% no pico de memória CUDA.

As reduções foram calculadas em relação aos valores observados para o Modelo 1.

## 7. Desempenho por Categoria

| Categoria | Modelo 1 | Modelo 2 |
|---|---:|---:|
| Radiodifusão | 2/5 | 2/5 |
| Conectividade e infraestrutura | 2/5 | 1/5 |
| Endereçamento e Correios | 0/5 | 2/5 |
| Inclusão e capacitação digital | 0/5 | 3/5 |
| Uso e setor de telecomunicações | 0/5 | 3/5 |
| Gestão e políticas públicas | 4/5 | 3/5 |
| Total | 8/30 | 14/30 |

O MiniLMv2 apresentou melhor desempenho geral, embora não tenha superado o outro candidato em todas as categorias.

A categoria Conectividade e Infraestrutura permaneceu particularmente desafiadora no banco de provas utilizado.

## 8. Decisão de Modelagem

O modelo selecionado foi:

MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli

A escolha considerou o equilíbrio entre desempenho observado e custo computacional.

O resultado de 46,67% de acurácia não é suficiente para justificar o uso da classificação como decisão automatizada definitiva.

Por esse motivo, a aplicação apresenta a categoria como uma sugestão temática.

As pontuações retornadas pelo modelo não são interpretadas como probabilidades calibradas de acerto.

## 9. Validação Complementar em CPU

Durante a preparação do Projeto de Bloco, o modelo foi executado em ambiente local com Python 3.14.10 e processamento em CPU.

Em um teste individual, foram observados:

| Métrica | Resultado |
|---|---:|
| Tempo de carregamento | 2,36 s |
| Tempo de inferência | 0,13 s |

O teste demonstra a viabilidade da execução local sem GPU naquele ambiente.

Esses resultados não substituem o benchmark realizado com os 30 exemplos nem permitem uma comparação direta entre CPU e GPU, pois os procedimentos e ambientes não foram equivalentes.

## 10. Validação da Integração com FastAPI

Em 06/12/2026, foi submetido à API o seguinte texto:

> Foram realizados cursos de alfabetização digital e capacitação tecnológica para idosos e pessoas de baixa renda.

O serviço retornou HTTP 200.

A categoria sugerida foi:

INCLUSAO_CAPACITACAO_DIGITAL

| Categoria | Pontuação |
|---|---:|
| Inclusão e capacitação digital | 84,56% |
| Uso e setor de telecomunicações | 7,60% |
| Conectividade e infraestrutura | 4,56% |
| Radiodifusão | 1,80% |
| Endereçamento e Correios | 0,89% |
| Gestão e políticas públicas | 0,59% |

A categoria sugerida é compatível com o conteúdo do texto submetido.

Esse teste demonstra a integração funcional do modelo à FastAPI, mas não constitui uma nova estimativa de acurácia.

A resposta completa da requisição está registrada no README.

## 11. Assistente ESG

O Assistente ESG utiliza o modelo openai/gpt-oss-20b por meio da API da Groq.

Sua função é interpretar os indicadores municipais previamente calculados pela aplicação.

O contexto disponibilizado inclui:

- Estatísticas descritivas.
- Municípios com indicadores extremos.
- Critérios de priorização territorial.
- Quantidade e proporção de municípios prioritários.
- Até cinco exemplos de municípios prioritários.
- Limitações metodológicas.

O modelo não realiza os cálculos estatísticos que fundamentam a análise.

## 12. Estratégia de Prompt Engineering

O prompt estabelece:

- Papel do assistente.
- Objetivo analítico.
- Fatos disponibilizados pela aplicação.
- Restrições de interpretação.
- Relação com os ODS.
- Orientações para reconhecer informações indisponíveis.

A memória conversacional é armazenada em st.session_state.

A versão final envia até três interações anteriores completas e a pergunta atual.

Somente interações concluídas com sucesso são incorporadas à memória.

## 13. Configuração da IA Generativa

| Parâmetro | Valor |
|---|---|
| Modelo | openai/gpt-oss-20b |
| Temperatura | 0.2 |
| Limite de tokens | 2048 |
| Esforço de raciocínio | low |
| Retorno do raciocínio | Desativado |
| Timeout HTTP | 30 segundos |

## 14. Avaliação Qualitativa do Assistente ESG

Foram realizados testes manuais com os indicadores de Rondônia.

| Critério | Resultado observado |
|---|---|
| Precisão dos indicadores | Renda de Vale do Anari corretamente informada como R$ 808,00 |
| Recuperação do contexto | Identificação de Vale do Anari em pergunta sem repetição do nome |
| Precisão do segundo indicador | Percentual sem internet corretamente informado como 25,43% |
| Reconhecimento de informação indisponível | Ausência de dados populacionais explicitamente reconhecida |
| Relação com ESG e ODS | Sugestões de aplicação apresentadas, com ressalvas interpretativas |

A avaliação é qualitativa e limitada aos exemplos testados.

Não foi construída uma estimativa quantitativa de acurácia para o Assistente ESG.

## 15. Falha Identificada e Ajuste de Configuração

Durante uma pergunta mais elaborada sobre os ODS 4, 9 e 10, o serviço retornou uma resposta que não pôde ser apresentada pela aplicação.

O limite original de geração era de 400 tokens.

A configuração foi modificada para 2048 tokens, com redução do esforço de raciocínio e inclusão de diagnósticos técnicos.

Após os ajustes, a pergunta foi respondida com sucesso.

A insuficiência de tokens constitui uma hipótese para a falha anterior, mas sua causa exata não foi confirmada isoladamente.

## 16. Avaliação Crítica das Respostas

Embora o assistente tenha apresentado corretamente os indicadores nos testes, foram observadas ressalvas na interpretação dos ODS.

O percentual de domicílios sem internet não mede diretamente o acesso a recursos educacionais digitais.

Também não permite concluir que a ausência de conexão decorre necessariamente de insuficiência de infraestrutura.

As recomendações relacionadas aos ODS devem ser interpretadas como possibilidades de investigação e planejamento, não como resultados diretamente comprovados pelos dados.

O prompt reduz riscos de respostas sem sustentação, mas não elimina a possibilidade de erros.

## 17. Limitações da Modelagem

- Banco de provas reduzido.
- Possibilidade de sobreposição entre categorias temáticas.
- Ausência de validação independente em um conjunto adicional de notícias.
- Pontuações não calibradas como probabilidades de acerto.
- Avaliação qualitativa limitada do Assistente ESG.
- Dependência de um serviço externo para a IA generativa.
- Contexto factual restrito aos indicadores selecionados pela aplicação.
- Necessidade de revisão humana dos resultados.

## 18. Considerações Finais

A seleção do modelo local foi fundamentada em uma comparação empírica entre dois candidatos.

A integração com a FastAPI permite utilizar a classificação temática em uma aplicação funcional.

O Assistente ESG complementa a análise quantitativa ao interpretar os resultados em linguagem natural, mantendo a responsabilidade pelos cálculos no código Python.

As duas funcionalidades demonstram aplicações distintas de inteligência artificial dentro do ciclo de Ciência de Dados.

## 19. Artefatos Relacionados

- [Banco de provas](banco_de_provas.csv)
- [Avaliação do Modelo 1](avaliar_modelo_1.py)
- [Avaliação do Modelo 2](avaliar_modelo_2.py)
- [Resultados do Modelo 1](resultado_modelo_1.csv)
- [Resultados do Modelo 2](resultado_modelo_2.csv)
- [Documentação original da escolha do modelo](../docs/escolha_do_modelo.md)
- [Implementação do modelo local](../src/analisador_llm.py)
- [Implementação do Assistente ESG](../pages/assistente_esg.py)
