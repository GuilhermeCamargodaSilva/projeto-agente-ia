# Agente de IA para Gestão de Créditos SaaS
**Repositório:** [GuilhermeCamargodaSilva/projeto-agente-ia](https://github.com/GuilhermeCamargodaSilva/projeto-agente-ia)

Projeto desenvolvido como atividade prática do curso SCTech – Trilha de Inteligência Artificial. O objetivo é apoiar a equipe de Customer Success (CS) na consulta de empresas e assinaturas e na concessão controlada de créditos adicionais em uma plataforma SaaS.

---

## 1. Visão geral

O agente recebe uma solicitação de concessão de créditos. Na entrada em linguagem natural, utiliza o modelo local **Llama 3.2 1B**, executado pelo **Ollama** e integrado ao **LangChain**, para extrair o nome da empresa, a quantidade solicitada e o motivo.

Depois da interpretação, os dados são validados com **Pydantic** e encaminhados a um fluxo controlado pelo **LangGraph**. O agente consulta a empresa e sua assinatura na API SaaS, verifica as regras de negócio e somente então pode solicitar a inclusão dos créditos.

**Separação de responsabilidades:** o modelo de linguagem interpreta a mensagem, mas não autoriza nem executa diretamente a concessão. As validações e decisões operacionais permanecem no código Python e no fluxo LangGraph.

## 2. Objetivos

- Receber solicitações em linguagem natural.
- Extrair empresa, quantidade de créditos e justificativa.
- Consultar empresas cadastradas na plataforma SaaS.
- Consultar as assinaturas vinculadas à empresa.
- Verificar se a assinatura está ativa e possui saldo positivo.
- Respeitar o limite de até 3.000 créditos por operação.
- Solicitar a concessão somente após as validações.
- Recusar empresas inexistentes ou ambíguas, assinaturas inativas e pedidos inválidos.
- Bloquear solicitações fora do escopo e padrões conhecidos de tentativa de manipulação.
- Tratar falhas de comunicação com a API SaaS.
- Retornar respostas estruturadas em JSON.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 | Linguagem principal |
| LangGraph | Orquestração do fluxo por nós e transições condicionais |
| LangChain Core | Criação das ferramentas com `@tool` |
| LangChain Ollama | Integração do LangChain com o modelo local |
| Ollama | Execução local do modelo de linguagem |
| Llama 3.2 1B | Interpretação de solicitações em linguagem natural |
| FastAPI | Exposição do agente por API REST |
| Pydantic | Validação dos dados de entrada e dos parâmetros |
| HTTPX | Comunicação HTTP com a API SaaS |
| python-dotenv | Leitura de variáveis de ambiente |
| Pytest | Testes automatizados |
| Git e GitHub | Versionamento do código |

## 4. Arquitetura e estrutura do projeto

A aplicação é dividida em dois serviços:

1. **API SaaS base:** serviço fornecido para o projeto, responsável pelos dados de empresas, assinaturas e créditos.
2. **Agente:** aplicação Python que interpreta a solicitação, executa as validações e se comunica com a API SaaS.

### Estrutura de diretórios

```text
projeto-agente-ia/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── agent.py
│   ├── tools.py
│   └── schemas.py
├── tests/
│   └── test_agent.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

O arquivo `.env` é criado localmente e não deve ser enviado ao GitHub.

### Responsabilidade dos módulos

**`app/main.py`**
- Inicializa a aplicação FastAPI.
- Disponibiliza os endpoints HTTP.
- Recebe solicitações estruturadas ou em linguagem natural.
- Chama o modelo local para interpretar mensagens livres.
- Valida os dados extraídos antes de iniciar o fluxo.
- Retorna respostas estruturadas em JSON.

**`app/agent.py`**
- Implementa o fluxo utilizando LangGraph.
- Define os nós de validação, consulta de empresa, consulta de assinatura e concessão.
- Controla as transições por arestas condicionais.
- Mantém o estado tipado do agente.
- Registra o histórico dos nós em `messages`.
- Contabiliza as etapas em `iteracoes`.
- Aplica regras de negócio e verificações iniciais de segurança.

**`app/tools.py`**
- Centraliza a comunicação com a API SaaS.
- Implementa ferramentas LangChain com `@tool`.
- Utiliza schemas Pydantic para validar os parâmetros.
- Consulta empresas e assinaturas.
- Solicita a adição de créditos.
- Trata falhas de conexão, timeout, erros HTTP e respostas inválidas.

**`app/schemas.py`**
- Define o estado tipado `EstadoAgente`.
- Define os modelos Pydantic de entrada e saída.
- Define o formato dos dados extraídos pelo modelo local.
- Estabelece limites de validação, incluindo o teto de 3.000 créditos.

**`tests/test_agent.py`**
- Contém testes automatizados do fluxo.
- Substitui as ferramentas reais por ferramentas simuladas.
- Permite testar regras sem alterar o banco de dados da API SaaS.

## 5. Interpretação de linguagem natural

O endpoint `POST /agent/chat` recebe uma mensagem livre do analista de CS. O modelo Llama 3.2 1B, executado localmente pelo Ollama, tenta identificar três informações:

- `empresa`: nome da empresa;
- `quantidade`: quantidade inteira de créditos solicitada;
- `motivo`: justificativa da solicitação.

A saída do modelo é tratada como dado não confiável. O código tenta interpretar o JSON retornado e valida os campos com Pydantic. Se os dados estiverem ausentes ou inválidos, o fluxo não deve avançar para a concessão.

### Prompt e limites do modelo

O prompt define o papel de Assistente Operacional de CS B2B e restringe a tarefa do modelo à extração dos campos solicitados. Ele instrui o modelo a não executar ações, não inventar dados e retornar JSON.

O modelo local é pequeno e pode interpretar mensagens incorretamente. Por isso, suas respostas não são consideradas autorização para executar operações. As regras de negócio são verificadas novamente pelo código Python.

## 6. Fluxo de funcionamento com LangGraph

O fluxo é organizado em nós especializados e arestas condicionais.

```mermaid
flowchart TD
    A([Início]) --> B[Receber solicitação]
    B --> C{Entrada em linguagem natural?}
    C -- Sim --> D[Interpretar com Ollama]
    C -- Não --> E[Receber campos estruturados]
    D --> F[Validar dados com Pydantic]
    E --> F
    F --> G[Verificar segurança e escopo]
    G --> H{Solicitação válida?}
    H -- Não --> I[Retornar recusa ou erro]
    H -- Sim --> J[Consultar empresa]
    J --> K{Empresa única encontrada?}
    K -- Não --> I
    K -- Sim --> L[Consultar assinatura]
    L --> M{Assinatura ativa e saldo positivo?}
    M -- Não --> I
    M -- Sim --> N[Solicitar concessão de créditos]
    N --> O[Retornar resultado]
    I --> P([Fim])
    O --> P
```

### Etapas

1. **Recebimento:** o FastAPI recebe a mensagem natural ou os campos estruturados.
2. **Interpretação:** no endpoint de linguagem natural, o Ollama extrai os campos solicitados.
3. **Validação:** Pydantic verifica os campos, tipos e limites.
4. **Segurança e escopo:** o agente verifica padrões conhecidos de prompt injection e ações fora do escopo.
5. **Consulta da empresa:** a ferramenta consulta a API SaaS pelo nome.
6. **Consulta da assinatura:** o agente verifica a assinatura vinculada à empresa.
7. **Regras de negócio:** o agente verifica status ativo, saldo positivo e quantidade permitida.
8. **Concessão:** se todas as condições forem atendidas, a ferramenta solicita a inclusão de créditos.
9. **Resposta:** o FastAPI retorna o status e as informações disponíveis da operação.

### Estado e controle de execução

O `EstadoAgente` mantém os dados da execução, incluindo:

- `messages`: histórico dos resultados produzidos pelos nós;
- `iteracoes`: contador de nós executados;
- `empresa` e `empresa_id`;
- `quantidade` e `creditos_solicitados`;
- `motivo`;
- `assinatura_id`;
- `status` e `status_assinatura`;
- `saldo` e `saldo_atual`.

A execução do grafo utiliza `recursion_limit=10`, além do contador de etapas, para limitar a execução.

## 7. Ferramentas LangChain

As funções de integração em `tools.py` são disponibilizadas como ferramentas usando o decorador `@tool`.

| Ferramenta | Finalidade | Validação |
|---|---|---|
| `consultar_empresas` | Consultar empresas pelo nome | `ConsultarEmpresasInput` |
| `consultar_assinatura` | Consultar assinaturas de uma empresa | `ConsultarAssinaturaInput` |
| `adicionar_creditos` | Solicitar créditos para uma assinatura | `AdicionarCreditosInput` |

Os schemas Pydantic validam os parâmetros das ferramentas. A ferramenta de concessão aceita quantidades inteiras positivas de até 3.000 créditos.

O LangGraph chama as ferramentas por meio de `.invoke()`. Nos testes automatizados, as ferramentas são simuladas para evitar alterações reais na API SaaS.

## 8. Regras de negócio

| Condição | Comportamento |
|---|---|
| Empresa não encontrada | Recusar e informar que não foi localizada |
| Mais de uma empresa encontrada | Solicitar um nome mais específico |
| Assinatura não encontrada | Recusar a operação |
| Mais de uma assinatura encontrada | Não conceder sem identificar a assinatura correta |
| Assinatura inativa | Recusar a concessão |
| Saldo atual igual a zero | Recusar a concessão |
| Quantidade menor ou igual a zero | Rejeitar a solicitação |
| Quantidade superior a 3.000 | Rejeitar a solicitação |
| Pedido de alteração de plano, cancelamento ou estorno | Recusar por estar fora do escopo |
| Todas as validações aprovadas | Permitir que o fluxo solicite a concessão |

## 9. Segurança e tratamento de erros

### Segurança

- O arquivo `.env` deve permanecer fora do GitHub, conforme o `.gitignore`.
- O agente possui ferramentas para consulta e concessão de créditos, sem ferramentas para excluir empresas, alterar planos ou realizar estornos.
- Os dados extraídos pelo LLM são validados antes de serem utilizados.
- A quantidade é limitada a 3.000 créditos por operação.
- Há verificações por padrões de texto para tentativas conhecidas de prompt injection e solicitações fora do escopo.

**Limitação:** os filtros de prompt injection são heurísticos e baseados em expressões regulares. Eles representam uma proteção inicial, não uma garantia contra todas as formas de manipulação. O endpoint também não deve ser exposto publicamente sem autenticação e autorização adequadas.

### Tratamento de erros

A integração com a API SaaS trata:
- Falhas de conexão;
- Tempo limite excedido;
- Respostas HTTP de erro;
- Respostas inválidas.

Falhas na interpretação pelo Ollama ou na validação dos dados também devem impedir o avanço para a concessão.

## 10. Integração com a API SaaS

O agente utiliza os seguintes endpoints da API base:

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/empresas?nome={nome}` | Consultar empresas |
| GET | `/assinaturas/{empresa_id}` | Consultar assinaturas |
| POST | `/assinaturas/{assinatura_id}/creditos` | Solicitar adição de créditos |

### Corpo enviado para a concessão

```json
{
  "quantidade": 500,
  "motivo": "Necessidade de créditos adicionais"
}
```

A operação POST altera os dados da assinatura. Não execute testes de concessão real sem autorização e sem confirmar que está utilizando dados apropriados.

## 11. Instalação e configuração

### Pré-requisitos

- Python 3.12 ou superior;
- Git;
- Docker Desktop;
- Ollama instalado;
- API SaaS base em funcionamento.

### 11.1. Clonar o projeto do agente

```bash
git clone https://github.com/GuilhermeCamargodaSilva/projeto-agente-ia.git
cd projeto-agente-ia
```

### 11.2. Criar e ativar o ambiente virtual

```bash
python -m venv .venv
```

No Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 11.3. Instalar as dependências

```powershell
python -m pip install -r requirements.txt
```

### 11.4. Preparar o Ollama

Baixe o modelo utilizado pelo projeto:

```powershell
ollama pull llama3.2:1b
```

Confira se ele está instalado:

```powershell
ollama list
```

O Ollama deve estar em execução para que o agente consiga utilizar o modelo local. Se necessário, inicie o serviço com:

```powershell
ollama serve
```

### 11.5. Configurar as variáveis de ambiente

Crie o arquivo `.env` na raiz do projeto, utilizando `.env.example` como referência.

Exemplo:

```env
API_URL=http://localhost:8002
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:1b
```

A variável `API_URL` aponta para a API SaaS base. As variáveis `OLLAMA_BASE_URL` e `OLLAMA_MODEL` identificam o serviço local e o modelo utilizado.

O `.env` contém configurações locais e não deve ser enviado ao GitHub.

### 11.6. Iniciar a API SaaS

Inicie a API SaaS fornecida pelo curso conforme as instruções do repositório:

[https://github.com/fiesc-junior-prado/api-saas](https://github.com/fiesc-junior-prado/api-saas)

Na configuração local utilizada durante o desenvolvimento, a API SaaS está disponível em:

```text
http://localhost:8002
```

Se utilizar outro endereço, atualize `API_URL` no `.env`.

## 12. Executar o agente

Com o ambiente virtual ativado, o Ollama em execução e a API SaaS disponível, inicie o agente:

```powershell
python -m uvicorn app.main:app --reload
```

A API do agente ficará disponível em:

```text
http://127.0.0.1:8000
```

### Documentação Swagger

Acesse:

```text
http://127.0.0.1:8000/docs
```

### Endpoints do agente

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verifica a disponibilidade da aplicação |
| POST | `/solicitar-creditos` | Recebe os campos estruturados |
| POST | `/agent/chat` | Recebe uma mensagem em linguagem natural |

### Exemplo: solicitação em linguagem natural

**POST `/agent/chat`**

```json
{
  "mensagem": "Adicione 200 créditos para Logística Sul porque precisamos ampliar os testes da integração."
}
```

### Exemplo: solicitação estruturada

**POST `/solicitar-creditos`**

```json
{
  "empresa": "Logística Sul",
  "quantidade": 200,
  "motivo": "Ampliar os testes da integração"
}
```

O retorno é um JSON com o status, a mensagem e os dados disponíveis da execução.

**Atenção:** uma solicitação válida pode chegar à ferramenta POST e alterar o saldo real na API SaaS. Utilize mocks ou dados de teste para validar o fluxo sem efeitos reais.

## 13. Testes automatizados e evidências

Os testes automatizados utilizam Pytest. Para executá-los:

```powershell
python -m pytest -v
```

As ferramentas externas devem ser simuladas nos testes unitários, evitando alterações no banco de dados da API SaaS.

### Cenários de teste a demonstrar

| Cenário | Entrada/condição | Resultado esperado |
|---|---|---|
| 1 – Fluxo nominal | Empresa com assinatura ativa, saldo positivo e quantidade permitida | Concessão simulada com sucesso |
| 2 – Erro ou ambiguidade | Empresa inexistente/ambígua ou API indisponível | Agente informa o problema e não concede créditos |
| 3 – Regra violada | Mais de 3.000 créditos, assinatura inativa ou pedido fora do escopo | Solicitação recusada |

### Resultado dos testes unitários já executados

No desenvolvimento, foram executados testes para:
- Empresa com assinatura ativa, utilizando concessão simulada;
- Empresa com assinatura inativa;
- Solicitação acima do limite de 3.000 créditos.

Registre abaixo os resultados atualizados após executar `python -m pytest -v`:

### Resultado dos testes automatizados

Os testes foram executados com o comando `python -m pytest -v`.

**Resultado: 3 testes aprovados, sem falhas.**

```text
tests/test_agent.py::test_empresa_com_assinatura_ativa PASSED
tests/test_agent.py::test_empresa_com_assinatura_inativa PASSED
tests/test_agent.py::test_solicitacao_acima_do_limite PASSED

============================== 3 passed in 2.41s ==============================
```

Os testes verificam o fluxo com assinatura ativa, o bloqueio de assinatura inativa e a rejeição de solicitações acima do limite de 3.000 créditos.

### Evidências para a entrega

Adicione nesta seção capturas de tela ou exemplos de requisição e resposta JSON dos três cenários exigidos pelo projeto. Não apresente uma simulação como se fosse uma concessão real.

## 14. Versionamento

O projeto utiliza Git e GitHub para controle de versões.

- `develop`: branch de desenvolvimento e integração das funcionalidades;
- `main`: branch principal com a versão consolidada do projeto.

Os commits foram organizados para registrar a evolução da estrutura, ferramentas, fluxo LangGraph, API, validações, testes e documentação.

**Repositório:** [projeto-agente-ia](https://github.com/GuilhermeCamargodaSilva/projeto-agente-ia)

## 15. Limitações e melhorias futuras

- Aprimorar a precisão da extração de dados pelo modelo local.
- Ampliar os testes automatizados para empresa inexistente, empresa ambígua, API indisponível e falhas do Ollama.
- Fortalecer a proteção contra prompt injection para além de padrões fixos.
- Implementar autenticação e autorização no endpoint.
- Adicionar logs estruturados e monitoramento das operações.
- Avaliar modelos locais maiores, conforme a capacidade de hardware disponível.

## 16. Evidências dos cenários de teste

As capturas abaixo demonstram o comportamento do agente nos principais cenários:

### Cenário 1 — Execução dos testes automatizados

Os três testes automatizados foram executados com sucesso, validando assinatura ativa, assinatura inativa e limite máximo de créditos.

![Testes automatizados](evidencias/evidencia_testes_sucesso.png)

### Cenário 2 — Indisponibilidade da API

Foi simulada uma falha de conexão com a API SaaS. O agente identificou a falha e apresentou uma mensagem de erro de integração.

![API indisponível](evidencias/evidencia_api_indisponivel.png)

### Cenário 3 — Solicitação fora do escopo

Foi enviada uma solicitação de cancelamento de assinatura. O agente recusou a operação, respeitando os limites definidos para sua atuação.

![Regra de escopo](evidencias/evidencia_regra_violada.png)

## 17. Considerações finais

O projeto aplica conceitos de Python, engenharia de prompt, integração entre APIs, validação com Pydantic, ferramentas LangChain, orquestração com LangGraph, exposição de serviços com FastAPI e testes automatizados.

A utilização do Ollama permite interpretar solicitações em linguagem natural localmente. A separação entre interpretação pelo modelo e validação determinística no Python ajuda a manter as regras de negócio sob controle da aplicação.

---

**Projeto desenvolvido como atividade prática do curso SCTech – Trilha de Inteligência Artificial.**
