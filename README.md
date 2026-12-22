# Extrator de palavras-chave de reuniões (P0)

Aplicação de terminal em Python que recebe o texto de uma discussão de reunião e usa o LLM **Gemini** (via API REST) para devolver **palavras-chave** e uma **frase curta de resumo**.

## Problema

Uma pessoa que participa de reuniões de trabalho precisa transformar discussões e conversas longas em uma lista curta de palavras-chave, porque ler cada mensagem por inteiro consome muito tempo e dificulta captar rapidamente do que se trata.

## Usuário

Profissional que precisa revisar rapidamente discussões de reuniões (atas, conversas de chat, transcrições).

## Por que usar um LLM?

Conversas de reunião são informais, misturam assuntos e não repetem as mesmas palavras. Métodos clássicos de extração (contagem de frequência, TF-IDF) tendem a devolver termos soltos e frequentes. Um LLM entende o contexto e produz expressões compostas que representam o assunto, além de uma frase de resumo.

## Como funciona

1. O texto é recebido pelo terminal (colado) ou de um arquivo `.txt`.
2. A entrada é validada: texto vazio ou grande demais é bloqueado antes de qualquer chamada.
3. A aplicação monta a solicitação e a envia ao Gemini por REST (`generateContent`), pedindo resposta em JSON.
4. A resposta é validada e exibida como lista de palavras-chave e um resumo.

### Organização do código

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Orquestra o fluxo e transforma os erros em mensagens para o usuário |
| `app/entrada.py` | Captura da entrada e validação |
| `app/config.py` | Carregamento da configuração (`.env`) |
| `app/prompt.py` | Preparação da solicitação |
| `app/client.py` | Chamada ao modelo (REST) e tratamento de falhas de comunicação |
| `app/parsing.py` | Tratamento da resposta |
| `app/saida.py` | Apresentação do resultado |
| `app/errors.py` | Erros da aplicação, com mensagens compreensíveis |
| `tests/` | Testes automatizados, sem chamada real ao modelo |

## Limites do projeto

Apenas Python, execução local, um único LLM, entrada e saída em texto. Não há interface gráfica, banco de dados, histórico de reuniões, múltiplos modelos nem implantação em nuvem.

## Requisitos

- Windows, macOS ou Linux
- Python 3.10 ou superior (testado apenas com Python 3.13.2)
- Bibliotecas: `requests`, `python-dotenv` e `pytest` (faixas de versão em `requirements.txt`)
- Uma chave de API do Gemini, gratuita no [Google AI Studio](https://aistudio.google.com/)

### Versões utilizadas

Ambiente em que o projeto foi desenvolvido e testado:

| Componente | Versão |
|---|---|
| Python | 3.13.2 |
| requests | 2.34.2 |
| python-dotenv | 1.2.4 |
| pytest | 9.2.0 |

O `requirements.txt` define as faixas aceitas (`requests>=2.32,<3`, `python-dotenv>=1.0,<2` e `pytest>=8`). As demais bibliotecas instaladas (`certifi`, `charset-normalizer`, `urllib3`, `colorama`, `iniconfig`, `packaging` e `Pygments`) são dependências instaladas automaticamente por essas três.

## Instalação (Windows, PowerShell)

```powershell
git clone https://github.com/fyfyy8h/p0-atividade.git
cd p0-atividade
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, rode `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` e tente novamente, ou use o Prompt de Comando com `.venv\Scripts\activate.bat`.

Em macOS ou Linux: `python3 -m venv .venv`, `source .venv/bin/activate` e `pip install -r requirements.txt`.

## Configuração do acesso ao Gemini

O acesso exige uma chave de API, que a aplicação lê do arquivo `.env`. O repositório não contém nenhuma chave.

1. Acesse o [Google AI Studio](https://aistudio.google.com/), abra a seção de chaves de API e crie uma chave.
2. Copie o arquivo de exemplo:
   ```powershell
   copy .env.example .env
   ```
3. Abra o `.env` e preencha `GEMINI_API_KEY` com a sua chave, sem aspas e sem espaços.

O `.env` está no `.gitignore` e nunca deve ser enviado ao GitHub. Não cole a chave em código, prints, issues ou vídeos. Se ela for exposta, revogue-a no Google AI Studio e crie outra.

Variáveis do `.env`:

| Variável | Obrigatória | Padrão | Função |
|---|---|---|---|
| `GEMINI_API_KEY` | Sim | — | Chave de acesso à API |
| `GEMINI_MODEL` | Não | `gemini-3.5-flash` | Modelo utilizado |
| `GEMINI_TEMPERATURE` | Não | `0.2` | Variação da resposta (0.0 a 2.0) |
| `GEMINI_MAX_OUTPUT_TOKENS` | Não | `2048` | Limite de tamanho da resposta |
| `GEMINI_TIMEOUT_SECONDS` | Não | `30` | Tempo máximo de espera pela API |

Os nomes de modelo mudam com o tempo. Se aparecer "modelo não encontrado", consulte a [documentação do Gemini](https://ai.google.dev/gemini-api/docs/models) e atualize `GEMINI_MODEL`. Se ocorrerem timeouts, aumente `GEMINI_TIMEOUT_SECONDS` ou use um modelo mais rápido, como `gemini-3.5-flash-lite`.

## Execução

Colando o texto no terminal. Quando o programa pedir, cole o texto e digite `FIM` em uma linha sozinha:

```powershell
python main.py
```

Ou lendo um arquivo de texto em UTF-8:

```powershell
python main.py --arquivo caminho\do\texto.txt
```

### Exemplo de entrada e saída

Entrada (texto fictício):

```
A REUNIAO FOI BASTANTE PROMISSORA TIVEMOS APRXIMADAMENTE 1 BILHAO DE NOVOS ACIONISTAS E 247 NOVOS PRODUTOS NOVOS NO ANO DE 2026 O QUE SIGNIFICA UM AUMENTO DE 200 POR CENTO COMPARADO A 2016.
FIM
```

Saída:

```
Palavras-chave:
  - novos acionistas
  - crescimento de duzentos por cento
  - ano de 2026
  - comparação com 2016
  - reunião promissora

Resumo: A reunião destacou o crescimento expressivo com um bilhão de acionistas e duzentos e quarenta e sete produtos em 2026.
```

A saída pode variar a cada execução.

## Tratamento de erros

A aplicação encerra com mensagem compreensível, sem exibir erro técnico extenso nem a chave:

| Situação | Mensagem exibida |
|---|---|
| Entrada vazia | `Erro: O texto está vazio. Informe a discussão que deseja analisar.` |
| Texto maior que 20.000 caracteres | Pede para dividir o texto em partes menores |
| Credencial ausente | `Erro: A chave da API não foi encontrada. Copie o arquivo .env.example para .env e preencha GEMINI_API_KEY.` |
| Credencial inválida ou sem permissão | Informa que a API recusou a chave ou negou o acesso (por exemplo, `HTTP 401`) e orienta a verificar a chave |
| Falha de comunicação | `Erro: Não foi possível conectar à API. Verifique sua conexão com a internet.` |
| Timeout | Informa que a API não respondeu no tempo definido e sugere aumentar `GEMINI_TIMEOUT_SECONDS` |
| Serviço indisponível (HTTP 5xx) | Informa a indisponibilidade e orienta tentar mais tarde |
| Limite de uso atingido (HTTP 429) | Pede para aguardar alguns instantes |
| Resposta vazia ou em formato inesperado | Informa que a resposta do modelo não pôde ser interpretada |

## Testes

### Testes reais (chamada real ao Gemini)

Feitos manualmente com `python main.py` e uma chave válida:

| Cenário | Como foi provocado | Resultado observado |
|---|---|---|
| Execução normal | Texto de reunião fictício (exemplo acima) | Palavras-chave e resumo exibidos |
| Entrada vazia | Digitar `FIM` sem colar texto | Mensagem de texto vazio; nada foi enviado à API |
| Credencial ausente | `GEMINI_API_KEY` removida do `.env` | Mensagem pedindo para preencher a chave |
| Credencial inválida | Chave alterada propositalmente | `HTTP 401` com mensagem controlada, sem traceback |
| Falha de comunicação | Internet desligada | Mensagem de falha de conexão |
| Timeout | `GEMINI_TIMEOUT_SECONDS=1` no `.env` | Mensagem informando que a API não respondeu no tempo definido e sugerindo aumentar `GEMINI_TIMEOUT_SECONDS`; encerrou sem traceback |

### Testes simulados (sem chamada real)

Os testes automatizados da pasta `tests/` substituem a API por respostas e erros simulados, portanto não usam a chave, não dependem de internet e não consomem o limite de uso. Cobrem:

- validação da entrada (vazia, só espaços, grande demais, leitura de arquivo);
- configuração (chave ausente, valores inválidos, parâmetros opcionais) e garantia de que a chave não aparece nos objetos exibidos;
- preparação da solicitação (a chave não é incluída no corpo enviado);
- falhas de comunicação simuladas: credencial recusada, modelo não encontrado, limite de uso (429), indisponibilidade (5xx), timeout, falha de conexão e resposta que não é JSON;
- interpretação de respostas válidas e inválidas (vazia, bloqueada, cortada pelo limite de tokens, formato inesperado);
- o fluxo completo do programa, com mensagens de erro compreensíveis e sem traceback.

Cenários como indisponibilidade (5xx) e limite de uso (429) não podem ser provocados de forma confiável com o serviço real, por isso são verificados apenas nos testes simulados.

## Execução dos testes

Com o ambiente virtual ativo:

```powershell
python -m pytest
```

## Registros de execução

A aplicação grava o arquivo `p0.log` (ignorado pelo Git) com data, modelo utilizado, tamanho da entrada em caracteres, status HTTP e tempo de resposta. Não grava chaves, tokens, credenciais nem o conteúdo dos textos analisados.

## Limitações conhecidas

- Textos acima de 20.000 caracteres são recusados.
- O modelo pode acrescentar detalhes que não estavam no texto original. Em um teste, o resumo afirmou que um processador da AMD era uma "substituição", o que a entrada não dizia. Revise o resultado antes de confiar nele.
- A qualidade das palavras-chave varia entre execuções.
- Em um teste inicial, a chamada ficou sem resposta por mais de 30 segundos (timeout). A espera pode ser aumentada em `GEMINI_TIMEOUT_SECONDS`, e trocar o modelo em `GEMINI_MODEL` também ajuda.
- O plano gratuito da API tem limites de uso e pode recusar chamadas ao atingi-los.
- Não use textos confidenciais de reuniões: confira os termos de uso de dados da sua conta do Gemini.

## Marcos do projeto (tags)

| Tag | O que contém |
|---|---|
| `p0-basico` | Fluxo mínimo: entrada no terminal, chamada ao Gemini e exibição da resposta |
| `p0-intermediario` | Código organizado em módulos, tratamento de erros e documentação de instalação e configuração |
| `p0-avancado` | Testes automatizados, registros de execução, versões documentadas e validação em ambiente limpo |

