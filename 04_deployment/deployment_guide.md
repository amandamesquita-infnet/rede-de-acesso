
# Deployment Guide

## Identificação

- Projeto: Rede de Acesso
- Autora: Amanda Amazonas Mesquita
- Etapa TDSP: Deployment
- Revisão: 06/12/2026

## 1. Objetivo

Documentar os procedimentos necessários à reprodução, configuração, execução e manutenção da aplicação Rede de Acesso.

A versão final possui implantação local validada, com separação entre interface, API, dados processados e serviços de inteligência artificial.

## 2. Arquitetura de Implantação

A aplicação é composta por:

| Componente | Responsabilidade |
|---|---|
| Streamlit | Interface multipágina |
| FastAPI | Disponibilização de dados e processamento de textos |
| Arquivos CSV | Armazenamento dos dados processados |
| MiniLMv2 | Classificação temática local |
| Groq API | Assistente ESG |
| GitHub | Versionamento e distribuição do código |

O Streamlit e a FastAPI são executados como processos separados.

## 3. Ambiente Validado

Durante a revisão final, a aplicação foi executada em:

- Sistema operacional Windows.
- Python 3.14.10.
- Ambiente virtual Python.
- Processamento do modelo local em CPU.
- Dependências registradas em requirements.txt.

A utilização de GPU não é obrigatória para a configuração validada.

O benchmark original da fase de modelagem foi realizado em um ambiente diferente, utilizando GPU.

## 4. Obtenção do Código

```powershell
git clone https://github.com/amandamesquita-infnet/rede-de-acesso.git
cd rede-de-acesso
```

## 5. Preparação do Ambiente

Criar o ambiente virtual:

```powershell
py -3.14 -m venv .venv
```

Ativar:

```powershell
.\.venv\Scripts\Activate.ps1
```

Caso necessário, permitir a execução do script apenas na sessão atual do PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Instalar as dependências:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

O arquivo requirements-api.txt referencia o arquivo principal de requisitos.

Essa estratégia evita manter configurações incompatíveis entre a interface e a API.

## 6. Download do Modelo Local

Executar:

```powershell
python src\baixar_modelo.py
```

Os arquivos serão armazenados em:

modelos/minilm_multilingual/

O download inicial exige conexão com a internet.

O conjunto de arquivos do modelo ocupa aproximadamente 445 MB.

Após o download, a inferência local não depende de chamadas a serviços externos.

Os pesos não são enviados ao GitHub.

## 7. Configuração da Groq

Para utilizar o Assistente ESG, é necessário obter uma chave válida em:

https://console.groq.com/keys

Criar o arquivo .env na raiz do projeto:

```text
GROQ_API_KEY=sua_chave_da_groq
```

A chave não deve ser compartilhada nem incorporada ao código-fonte.

A ausência dessa configuração impede a utilização do Assistente ESG, mas não exige a interrupção das demais funcionalidades.

## 8. Inicialização da FastAPI

Em um terminal com o ambiente virtual ativado:

```powershell
python -m uvicorn api:app --reload
```

Endereço local:

http://127.0.0.1:8000/

Documentação:

http://127.0.0.1:8000/docs

A rota inicial permite verificar a disponibilidade do serviço e do modelo local.

## 9. Inicialização do Streamlit

Em outro terminal:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

Endereço normalmente utilizado:

http://localhost:8501

Os dois processos devem permanecer em execução durante a utilização da aplicação.

## 10. Configuração do Endereço da API

A variável de ambiente REDE_API_URL permite configurar o endereço utilizado pelo Streamlit.

O valor padrão é:

http://127.0.0.1:8000

Exemplo:

```powershell
$env:REDE_API_URL = "http://127.0.0.1:8000"
python -m streamlit run app.py
```

As requisições da interface são centralizadas em src/cliente_api.py.

## 11. Gerenciamento do Modelo Local

O modelo é carregado durante o ciclo de vida da FastAPI.

A inferência utiliza uma thread dedicada.

O controle de concorrência limita o processamento simultâneo de solicitações.

O tempo limite de espera no servidor é de 20 segundos.

O timeout do cliente para classificação é de 30 segundos.

Se o limite do servidor for atingido, a API retorna HTTP 504.

A inferência iniciada pode continuar em execução após a resposta HTTP. Por isso, o bloqueio permanece ativo até a conclusão efetiva da tarefa.

## 12. Gerenciamento dos Dados

Os dados processados estão disponíveis em:

02_data_ingest_understanding/data/

A execução da aplicação não depende de nova coleta dos indicadores municipais ou das notícias.

A atualização das fontes é realizada separadamente do dashboard.

Após dificuldades de reprodução da coleta original, a aquisição foi adaptada à API REST identificada mediante investigação com Selenium. A versão final disponibiliza 198 notícias, preservando separadamente a base histórica de 89 registros.

A execução dos scripts de coleta não é necessária para reproduzir a aplicação entregue.

## 13. Cache e Estado de Sessão

Os dados públicos consultados pelo Assistente ESG e pela página de Dados Complementares utilizam cache com validade de 300 segundos.

A memória conversacional e os arquivos complementares permanecem associados à sessão do usuário.

Essas informações não são armazenadas no cache compartilhado.

## 14. Tratamento de Falhas

| Ocorrência | Comportamento previsto |
|---|---|
| FastAPI indisponível | Mensagem de falha na consulta |
| Modelo local indisponível | HTTP 503 na classificação |
| Modelo ocupado | HTTP 503 |
| Entrada inválida | HTTP 422 personalizado |
| Inferência acima do limite | HTTP 504 |
| Erro interno | HTTP 500 |
| Chave da Groq ausente | Orientação de configuração |
| Limite de requisições da Groq | Mensagem específica ao usuário |
| Timeout da Groq | Mensagem de tempo excedido |

## 15. Segurança

Os seguintes elementos devem permanecer fora do versionamento:

- Arquivo .env.
- Ambiente virtual .venv.
- Pesos e arquivos locais do modelo.
- Arquivos temporários e configurações pessoais desnecessárias.

Os dados enviados pelo usuário não devem conter informações pessoais ou sensíveis.

O Assistente ESG utiliza um serviço externo de IA e recebe o contexto factual e as mensagens necessárias à interação.

## 16. Verificação da Implantação

Após iniciar os serviços, devem ser realizadas as seguintes verificações:

1. Confirmar a disponibilidade da FastAPI.
2. Verificar o carregamento do modelo.
3. Abrir a documentação Swagger.
4. Acessar a página inicial do Streamlit.
5. Consultar os indicadores municipais.
6. Visualizar o gráfico de dispersão.
7. Executar uma classificação temática.
8. Consultar o Assistente ESG, quando a chave estiver configurada.
9. Executar os testes automatizados.

A suíte de testes pode ser executada com:

```powershell
python 05_acceptance\teste_api.py
```

## 17. Manutenção e Continuidade

A manutenção futura deverá considerar:

- Atualização controlada das dependências.
- Verificação das fontes externas.
- Adaptação do coletor de notícias.
- Avaliação periódica dos modelos.
- Ampliação dos testes.
- Revisão dos prompts.
- Monitoramento das limitações dos serviços externos.

Alterações nos dados ou modelos devem ser acompanhadas de novas verificações.

## 18. Implantação Pública

A implantação validada nesta versão é local.

Uma implantação pública exigiria avaliar:

- Hospedagem do Streamlit.
- Hospedagem independente ou integrada da FastAPI.
- Recursos de memória e processamento para o modelo local.
- Armazenamento dos pesos.
- Gerenciamento seguro das credenciais.
- Limites e custos dos serviços utilizados.

As URLs localhost não representam endereços públicos.

A publicação online da aplicação não foi validada nesta etapa.

## 19. Artefatos Relacionados

- [README](../README.md)
- [Requisitos](../requirements.txt)
- [FastAPI](../api.py)
- [Aplicação Streamlit](../app.py)
- [Configuração](../config.py)
- [Download do modelo](../src/baixar_modelo.py)
- [Testes automatizados](../05_acceptance/teste_api.py)

## 20. Reprodução da Aquisição Textual e dos Diagnósticos

<!-- Consolidacao da aquisicao textual - PB -->

A aplicação principal utiliza os arquivos CSV
processados e não depende de nova aquisição
a cada inicialização.

### Dependências

| Arquivo | Finalidade |
|---|---|
| requirements.txt | Execução principal |
| requirements-api.txt | Execução da API |
| requirements-diagnostico.txt | Ferramentas complementares de diagnóstico |

O Selenium 4.54.0 foi incorporado exclusivamente
ao conjunto de dependências de diagnóstico.

Durante a validação, foi identificado conflito
entre o Selenium e a versão anteriormente fixada
do certifi.

O requirements.txt foi atualizado para
certifi==2026.11.20.

A instalação de requirements-diagnostico.txt
foi concluída no ambiente utilizado, e pip check
não identificou incompatibilidades.

### Diagnóstico da fonte externa

```powershell
python -m pip install -r requirements-diagnostico.txt
python 02_data_ingest_understanding/diagnostico_selenium_mcom.py
python 02_data_ingest_understanding/validar_api_mcom.py
python 02_data_ingest_understanding/diagnostico_paginacao_mcom.py
```

Os dois primeiros scripts Python utilizam
o navegador Chrome.

### Atualização dos dados textuais

```powershell
python 02_data_ingest_understanding/coleta_noticias_mcom_api.py
```

O coletor utiliza Requests e Pandas.

A aquisição não exige Selenium e não modifica
automaticamente a base oficial.

O arquivo noticias_mcom_api.csv deve ser
validado antes de substituir noticias_mcom.csv.

A base noticias_mcom_historico_tp3.csv permanece
preservada como referência histórica.

### Verificação da atualização

Após a aprovação da nova base, deve-se verificar
o endpoint GET /noticias e a página Notícias.

A página utiliza cache de dados públicos com
validade de 300 segundos.

Após futuras atualizações, pode ser necessário
aguardar a expiração ou limpar o cache da aplicação.

A instalação integral em um ambiente novo
permanece como verificação complementar.
