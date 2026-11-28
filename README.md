# Agente de IA para Gestão de Créditos SaaS

## Repositório

**GitHub:** https://github.com/GuilhermeCamargodaSilva/projeto-agente-ia

O código-fonte, a documentação e o histórico de desenvolvimento estão disponíveis neste repositório.

---

## 1. Visão geral

Este projeto foi desenvolvido como atividade prática do curso SCTech – Trilha de Inteligência Artificial.

A solução consiste em um agente automatizado para processar solicitações de créditos adicionais em uma plataforma SaaS. O agente recebe os dados da solicitação, identifica a empresa, consulta sua assinatura e verifica as regras de negócio antes de solicitar a concessão dos créditos.

O fluxo é organizado com **LangGraph**, as ferramentas de integração utilizam **LangChain**, e o **FastAPI** disponibiliza o agente por meio de uma API REST.

A comunicação com a plataforma SaaS é realizada por requisições HTTP utilizando HTTPX.

> **Escopo atual:** o fluxo implementado utiliza validações e decisões determinísticas. O Ollama está disponível no ambiente de desenvolvimento, mas um modelo de linguagem não participa atualmente das decisões nem do processamento da solicitação.

## 2. Objetivos do projeto

- Identificar empresas cadastradas na plataforma SaaS.
- Consultar as assinaturas vinculadas a cada empresa.
- Verificar a situação da assinatura.
- Validar se o saldo atual de créditos é positivo.
- Respeitar o limite máximo de 3.000 créditos por operação.
- Solicitar a concessão de créditos quando todas as condições forem atendidas.
- Bloquear solicitações que não pertencem ao escopo do agente.
- Identificar padrões conhecidos de tentativa de manipulação das instruções.
- Tratar falhas de comunicação com a API externa.
- Retornar respostas estruturadas em JSON.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 | Linguagem principal |
| LangGraph | Construção e gerenciamento do fluxo do agente |
| LangChain Core | Implementação das ferramentas com `@tool` |
| FastAPI | Criação da API REST |
| Pydantic | Validação e estruturação dos dados |
| HTTPX | Comunicação com a API SaaS |
| python-dotenv | Carregamento de variáveis de ambiente |
| Pytest | Testes automatizados |
| Ollama | Ambiente local disponível para modelos de linguagem; não utilizado pelo fluxo atual |
| Git e GitHub | Versionamento e armazenamento do código |

## 4. Arquitetura do projeto

O projeto foi organizado em módulos para separar responsabilidades e facilitar a manutenção.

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

O arquivo `.env` é criado localmente pelo desenvolvedor e não deve ser enviado ao GitHub.

### Responsabilidade dos módulos

**`main.py`**
- Inicializa a aplicação FastAPI.
- Disponibiliza os endpoints.
- Recebe e valida os dados da solicitação.
- Invoca o agente com limite de execução.
- Retorna respostas estruturadas.

**`agent.py`**
- Implementa o fluxo utilizando LangGraph.
- Organiza o processamento em nós especializados.
- Controla decisões por meio de arestas condicionais.
- Gerencia o estado tipado do agente.
- Mantém o histórico de execução no campo `messages`.
- Contabiliza os nós executados no campo `iteracoes`.
- Aplica validações de negócio e verificações de segurança.
- Encaminha solicitações aprovadas para a concessão de créditos.

**`tools.py`**
- Centraliza a comunicação com a API SaaS.
- Implementa ferramentas com o decorador `@tool` do LangChain.
- Define schemas Pydantic para validar os parâmetros das ferramentas.
- Consulta empresas e assinaturas.
- Solicita a adição de créditos.
- Carrega configurações por variáveis de ambiente.
- Trata erros de comunicação HTTP.

**`schemas.py`**
- Define o estado tipado utilizado pelo agente.
- Define os modelos Pydantic de entrada.
- Estabelece limites e validações dos dados recebidos.

**`tests/test_agent.py`**
- Contém os testes automatizados.
- Simula as ferramentas e respostas da API externa.
- Verifica cenários de assinatura ativa, assinatura inativa e quantidade acima do limite.
- Evita alterações reais no banco de dados durante os testes.

## 5. Fluxo de funcionamento do agente

O processamento é organizado em nós e decisões condicionais do LangGraph.

```mermaid
flowchart TD
    A([Início]) --> B[Receber solicitação]
    B --> C[Validar entrada e segurança]
    C --> D{Solicitação válida?}
    D -- Não --> E[Retornar bloqueio ou erro]
    D -- Sim --> F[Consultar empresa]
    F --> G{Empresa identificada?}
    G -- Não --> H[Retornar erro de identificação]
    G -- Sim --> I[Consultar assinatura]
    I --> J{Assinatura apta?}
    J -- Não --> K[Retornar motivo da recusa]
    J -- Sim --> L[Adicionar créditos]
    L --> M[Retornar resultado e saldo atualizado]
    E --> N([Fim])
    H --> N
    K --> N
    M --> N
```

### Etapas do processamento

1. **Recebimento:** o FastAPI recebe os dados da solicitação.
2. **Validação:** verifica campos obrigatórios, limites e padrões conhecidos de solicitações maliciosas.
3. **Identificação da empresa:** consulta a API SaaS para localizar a empresa.
4. **Consulta da assinatura:** verifica a assinatura vinculada à empresa.
5. **Validação das regras:** verifica se a assinatura está ativa e se o saldo é positivo.
6. **Concessão:** se as condições forem atendidas, solicita a adição dos créditos à API SaaS.
7. **Resposta:** retorna o resultado e, em caso de sucesso, o saldo atualizado.

### Estado e controle de execução

O estado tipado (`EstadoAgente`) mantém os dados operacionais da solicitação, incluindo empresa, quantidade, motivo, identificadores, status e saldo.

Também contém:

- `messages`: histórico dos resultados produzidos pelos nós durante a execução.
- `iteracoes`: contador de nós executados no fluxo.

A chamada do grafo utiliza `recursion_limit=10` como limite de segurança para a execução.

## 6. Ferramentas LangChain

As funções de integração em `tools.py` são expostas como ferramentas por meio do decorador `@tool`.

| Ferramenta | Finalidade | Entrada validada |
|---|---|---|
| `consultar_empresas` | Consulta empresas pelo nome | `ConsultarEmpresasInput` |
| `consultar_assinatura` | Consulta assinaturas de uma empresa | `ConsultarAssinaturaInput` |
| `adicionar_creditos` | Solicita créditos para uma assinatura | `AdicionarCreditosInput` |

Os schemas utilizam Pydantic para validar os parâmetros. A ferramenta de concessão limita a quantidade a valores entre 1 e 3.000 créditos.

O LangGraph invoca as ferramentas por meio de `.invoke()`. Nos testes automatizados, ferramentas simuladas reproduzem essa interface, sem chamar a API real.

## 7. Regras de negócio

| Regra | Comportamento esperado |
|---|---|
| Empresa inexistente | Bloquear a solicitação |
| Empresa com identificação ambígua | Bloquear a solicitação |
| Assinatura inexistente | Bloquear a solicitação |
| Assinatura inativa | Recusar a concessão |
| Saldo de créditos igual a zero | Recusar a concessão |
| Saldo de créditos positivo | Permitir continuidade da validação |
| Quantidade igual ou inferior a zero | Rejeitar a solicitação |
| Quantidade superior a 3.000 | Rejeitar a solicitação |
| Alteração de plano | Bloquear por estar fora do escopo |
| Cancelamento de assinatura | Bloquear por estar fora do escopo |
| Solicitação de estorno | Bloquear por estar fora do escopo |

A concessão somente é solicitada quando a solicitação passa pelas validações implementadas.

## 8. Segurança e tratamento de erros

Foram implementadas medidas para reduzir falhas e impedir operações fora do escopo funcional do agente.

### Validação de segurança

- Identificação de padrões conhecidos de prompt injection.
- Bloqueio de solicitações que tentam alterar as instruções do agente.
- Bloqueio de operações fora do escopo definido.
- Validação dos dados recebidos com Pydantic.
- Limitação da quantidade solicitada a 3.000 créditos por operação.

A identificação de prompt injection utiliza padrões de texto e expressões regulares. Essa abordagem oferece uma camada inicial de proteção, mas não representa uma solução completa contra todas as formas de manipulação.

### Tratamento de erros da API

A integração trata situações como:

- Falha de conexão com a API SaaS.
- Tempo limite de resposta excedido.
- Erros de resposta HTTP.
- Respostas inválidas da API externa.

As falhas de integração são convertidas em mensagens controladas pela aplicação.

## 9. Integração com a API SaaS

O agente utiliza a API SaaS disponibilizada para consultar empresas, verificar assinaturas e solicitar créditos adicionais.

### Endpoints utilizados

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/empresas?nome={nome}` | Consultar empresas |
| GET | `/assinaturas/{empresa_id}` | Consultar assinaturas |
| POST | `/assinaturas/{assinatura_id}/creditos` | Solicitar adição de créditos |

### Exemplo do corpo enviado para concessão de créditos

```json
{
  "quantidade": 500,
  "motivo": "Necessidade de créditos adicionais"
}
```

A API retorna os dados atualizados da assinatura, incluindo o saldo de créditos.

> **Atenção:** a operação de adição de créditos modifica os dados da assinatura na plataforma SaaS. Testes de integração com concessões reais devem ser realizados somente com autorização e dados apropriados.

## 10. Instalação e configuração

### Pré-requisitos

- Python 3.12 ou superior.
- Git.
- Docker Desktop.
- API SaaS do projeto em funcionamento.

### 10.1. Clonar o repositório

```bash
git clone https://github.com/GuilhermeCamargodaSilva/projeto-agente-ia.git
```

Acesse a pasta:

```bash
cd projeto-agente-ia
```

### 10.2. Criar o ambiente virtual

```bash
python -m venv .venv
```

Ativar no Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 10.3. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 10.4. Configurar as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto utilizando o `.env.example` como referência.

Configure o endereço da API SaaS:

```env
API_URL=http://localhost:8002
```

A biblioteca `python-dotenv` carrega essa configuração automaticamente.

O arquivo `.env` contém configurações locais e não deve ser enviado ao GitHub.

### 10.5. Iniciar a API SaaS

A API SaaS precisa estar em execução para que o agente consiga consultar empresas, consultar assinaturas e solicitar créditos.

Na configuração padrão, o endereço utilizado é:

```text
http://localhost:8002
```

Caso a API esteja disponível em outro endereço, ajuste `API_URL` no arquivo `.env`.

## 11. Executando a aplicação

Com o ambiente virtual ativado e a API SaaS em funcionamento, execute:

```bash
python -m uvicorn app.main:app --reload
```

A API do agente ficará disponível em:

```text
http://127.0.0.1:8000
```

### Documentação interativa

O FastAPI disponibiliza a documentação Swagger:

```text
http://127.0.0.1:8000/docs
```

### Endpoints do agente

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verifica o funcionamento da aplicação |
| POST | `/solicitar-creditos` | Processa uma solicitação de créditos |

### Exemplo de requisição

**POST `/solicitar-creditos`**

```json
{
  "empresa": "Logística Sul",
  "quantidade": 500,
  "motivo": "Necessidade de créditos adicionais"
}
```

O agente processa os dados e retorna um JSON com o status, a mensagem e os campos disponíveis do resultado, incluindo a quantidade de iterações.

O endpoint recebe os campos estruturados `empresa`, `quantidade` e `motivo`; não recebe uma mensagem livre para interpretação por um LLM.

## 12. Testes automatizados

Os testes foram desenvolvidos utilizando Pytest.

Para executar todos os testes:

```bash
python -m pytest -v
```

### Cenários implementados

| Teste | Cenário | Resultado esperado |
|---|---|---|
| 1 | Empresa com assinatura ativa e saldo positivo | Concessão simulada com sucesso |
| 2 | Empresa com assinatura inativa | Solicitação recusada |
| 3 | Solicitação acima de 3.000 créditos | Solicitação inválida |

Os testes utilizam ferramentas simuladas, evitando alterações reais no banco de dados durante sua execução.

### Resultado obtido durante o desenvolvimento

```text
tests/test_agent.py::test_empresa_com_assinatura_ativa PASSED
tests/test_agent.py::test_empresa_com_assinatura_inativa PASSED
tests/test_agent.py::test_solicitacao_acima_do_limite PASSED

3 passed
```

**Resultado:** os três testes automatizados foram executados e aprovados durante o desenvolvimento.

## 13. Versionamento

O desenvolvimento utiliza Git para controle de versões e GitHub para armazenamento do código-fonte.

Foram utilizadas duas branches:

- `develop`: branch destinada ao desenvolvimento e implementação das funcionalidades.
- `main`: branch principal, contendo a versão integrada do projeto.

O histórico de commits permite acompanhar a evolução e as alterações realizadas durante o desenvolvimento.

## 14. Limitações e melhorias futuras

- Integrar um modelo de linguagem ao fluxo para interpretar solicitações em linguagem natural.
- Ampliar a cobertura de testes para empresa inexistente, empresa ambígua, API indisponível e tentativas de prompt injection.
- Implementar autenticação e autorização para proteger o endpoint de concessão de créditos.
- Aprimorar a proteção contra prompt injection para além de padrões fixos de texto.
- Adicionar registros estruturados e monitoramento das operações.

## 15. Considerações finais

O desenvolvimento deste projeto possibilitou aplicar conhecimentos de Python, integração entre APIs, validação de dados, tratamento de exceções, testes automatizados e construção de fluxos utilizando LangGraph e ferramentas LangChain.

A solução demonstra como um fluxo automatizado pode consultar informações externas, aplicar regras de negócio e solicitar operações de forma estruturada.

O projeto também reforça a importância de segurança, organização do código, controle de execução e testes no desenvolvimento de aplicações baseadas em agentes.

---

**Projeto desenvolvido como atividade prática do curso SCTech – Trilha de Inteligência Artificial.**
