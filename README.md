#  Agente de IA para Gestão de Créditos SaaS

## Repositório

**GitHub:** [GuilhermeCamargodaSilva/projeto-agente-ia](https://github.com/GuilhermeCamargodaSilva/projeto-agente-ia)

O código-fonte, a documentação e o histórico de desenvolvimento estão disponíveis neste repositório.

---

## 1. Visão geral

Este projeto foi desenvolvido como atividade prática do curso SCTech – Trilha de Inteligência Artificial.

A solução consiste em um agente automatizado para gerenciamento de solicitações de créditos adicionais em uma plataforma SaaS.

O agente recebe uma solicitação, identifica a empresa, consulta sua assinatura e verifica as regras de negócio antes de permitir a concessão de créditos adicionais.

O processamento é organizado por meio de um fluxo desenvolvido com **LangGraph**, enquanto o **FastAPI** disponibiliza o agente por meio de uma API REST.

A comunicação com a plataforma SaaS é realizada por requisições HTTP, utilizando a biblioteca HTTPX.

## 2. Objetivos do projeto

- Identificar empresas cadastradas na plataforma SaaS.
- Consultar as assinaturas vinculadas a cada empresa.
- Verificar a situação da assinatura.
- Validar o saldo atual de créditos.
- Respeitar o limite máximo de 3.000 créditos por operação.
- Realizar a concessão de créditos quando todas as condições forem atendidas.
- Bloquear solicitações que não pertencem ao escopo do agente.
- Identificar padrões conhecidos de tentativa de manipulação das instruções.
- Tratar falhas de comunicação com a API externa.
- Retornar respostas estruturadas em JSON.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 | Linguagem principal do projeto |
| LangGraph | Construção e gerenciamento do fluxo do agente |
| LangChain Core | Componentes do ecossistema LangChain |
| FastAPI | Criação da API REST |
| Pydantic | Validação e estruturação dos dados |
| HTTPX | Comunicação com a API SaaS |
| python-dotenv | Carregamento das variáveis de ambiente |
| Pytest | Testes automatizados |
| Ollama | Ambiente local disponível para execução de modelos de linguagem |
| Git e GitHub | Versionamento e gerenciamento do código |

**Observação sobre o modelo de linguagem:** a versão atual do fluxo implementa validações e decisões determinísticas por meio de regras de negócio e nós do LangGraph. Embora o ambiente tenha suporte ao Ollama, um modelo de linguagem não participa atualmente das decisões de concessão de créditos.

## 4. Arquitetura do projeto

O projeto foi organizado em módulos para separar as responsabilidades e facilitar a manutenção.

### Estrutura de diretórios

```text
projeto-agente-ia/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── agent.py
│   ├── tools.py
│   └── schemas.py
│
├── tests/
│   └── test_agent.py
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Responsabilidade dos módulos

**`main.py`**
- Inicializa a aplicação FastAPI.
- Disponibiliza os endpoints.
- Recebe as solicitações.
- Retorna as respostas estruturadas.

**`agent.py`**
- Implementa o fluxo utilizando LangGraph.
- Executa as validações.
- Controla as decisões e os caminhos do agente.
- Gerencia a consulta de empresas e assinaturas.
- Encaminha solicitações aprovadas para a concessão de créditos.

**`tools.py`**
- Centraliza a comunicação com a API SaaS.
- Consulta empresas.
- Consulta assinaturas.
- Realiza a solicitação de créditos adicionais.
- Carrega configurações por variáveis de ambiente.
- Trata erros de comunicação HTTP.

**`schemas.py`**
- Define o estado tipado utilizado pelo agente.
- Define os modelos de entrada com Pydantic.
- Estabelece limites e validações dos dados recebidos.

**`tests/test_agent.py`**
- Contém os testes automatizados.
- Simula respostas da API externa.
- Verifica diferentes cenários de processamento.

## 5. Fluxo de funcionamento do agente

O processamento é organizado em etapas, utilizando nós e decisões condicionais do LangGraph.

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

1. **Recebimento:** o agente recebe os dados da solicitação.
2. **Validação:** verifica os campos obrigatórios, os limites e padrões conhecidos de solicitações maliciosas.
3. **Identificação da empresa:** consulta a API SaaS para localizar a empresa solicitante.
4. **Consulta da assinatura:** verifica a assinatura vinculada à empresa.
5. **Validação das regras:** verifica o status da assinatura e o saldo disponível.
6. **Concessão:** se todas as condições forem atendidas, solicita a adição dos créditos.
7. **Resposta:** retorna o resultado do processamento e, em caso de sucesso, o saldo atualizado.

## 6. Regras de negócio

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

A concessão somente é realizada quando a solicitação passa pelas validações implementadas.

## 7. Segurança e tratamento de erros

Foram implementadas medidas para reduzir falhas e impedir operações não autorizadas pelo escopo funcional do agente.

### Validação de segurança

- Identificação de padrões conhecidos de prompt injection.
- Bloqueio de solicitações que tentam alterar as instruções do agente.
- Bloqueio de operações fora do escopo definido.
- Validação dos dados recebidos com Pydantic.
- Limitação da quantidade solicitada a 3.000 créditos por operação.

A identificação de prompt injection utiliza padrões de texto e expressões regulares. Essa abordagem oferece uma camada inicial de proteção, mas não representa uma solução completa contra todas as formas de manipulação.

### Tratamento de erros da API

A integração utiliza tratamento de exceções para situações como:

- Falha de conexão com a API SaaS.
- Tempo limite de resposta excedido.
- Erros de resposta HTTP.
- Respostas inválidas da API externa.

Esses tratamentos permitem retornar mensagens controladas em vez de expor diretamente erros internos ao usuário.

## 8. Integração com a API SaaS

O agente utiliza a API SaaS disponibilizada pelo professor para consultar empresas, verificar assinaturas e solicitar créditos adicionais.

### Endpoints utilizados

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/empresas?nome={nome}` | Consultar empresas |
| GET | `/assinaturas/{empresa_id}` | Consultar assinaturas |
| POST | `/assinaturas/{assinatura_id}/creditos` | Solicitar adição de créditos |

### Exemplo de solicitação à API SaaS

```json
{
    "quantidade": 500,
    "motivo": "Necessidade de créditos adicionais"
}
```

A API retorna os dados atualizados da assinatura, incluindo o saldo de créditos.

**Importante:** a operação de adição de créditos modifica os dados da assinatura na plataforma SaaS. Testes de integração com concessões reais devem ser realizados somente com autorização e dados apropriados.

## 9. Instalação e configuração

### Pré-requisitos

- Python 3.12 ou superior.
- Git.
- Docker Desktop.
- API SaaS do projeto em funcionamento.

### 9.1. Clonar o repositório

```bash
git clone https://github.com/GuilhermeCamargodaSilva/projeto-agente-ia.git
```

Acesse a pasta:

```bash
cd projeto-agente-ia
```

### 9.2. Criar o ambiente virtual

```bash
python -m venv .venv
```

Ativar no Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 9.3. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

### 9.4. Configurar as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto, utilizando o `.env.example` como referência.

Configure o endereço da API SaaS:

```env
API_URL=http://localhost:8002
```

O projeto utiliza a biblioteca `python-dotenv` para carregar essa configuração automaticamente.

O arquivo `.env` contém configurações locais e não deve ser enviado ao GitHub.

### 9.5. Iniciar a API SaaS

A API SaaS precisa estar em execução para que o agente consiga realizar consultas e operações.

Na configuração padrão, o endereço utilizado é:

```text
http://localhost:8002
```

Caso a API esteja disponível em outro endereço, ajuste a variável `API_URL` no arquivo `.env`.

## 10. Executando a aplicação

Com o ambiente virtual ativado e a API SaaS em funcionamento, execute:

```bash
python -m uvicorn app.main:app --reload
```

A API do agente ficará disponível em:

```text
http://127.0.0.1:8000
```

### Documentação interativa

O FastAPI disponibiliza a documentação Swagger para visualizar e testar os endpoints:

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

O agente processa a solicitação e retorna um JSON com o status e a mensagem correspondente.

## 11. Testes automatizados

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

Os testes utilizam simulação das respostas da API externa, evitando alterações reais no banco de dados durante sua execução.

### Resultado obtido durante o desenvolvimento

```text
============================= test session starts =============================
collected 3 items

tests/test_agent.py::test_empresa_com_assinatura_ativa PASSED
tests/test_agent.py::test_empresa_com_assinatura_inativa PASSED
tests/test_agent.py::test_solicitacao_acima_do_limite PASSED

============================== 3 passed ======================================
```

**Resultado:** os três cenários automatizados foram executados e aprovados.

## 12. Versionamento

O desenvolvimento utiliza Git para controle de versões e GitHub para armazenamento do código-fonte.

Foram utilizadas duas branches:

- `develop`: branch destinada ao desenvolvimento e implementação das funcionalidades.
- `main`: branch principal, contendo a versão integrada do projeto.

O histórico de commits permite acompanhar a evolução e as alterações realizadas durante o desenvolvimento.

## 13. Considerações finais

O desenvolvimento deste projeto possibilitou aplicar conhecimentos de programação Python, integração entre APIs, validação de dados, tratamento de exceções, testes automatizados e construção de fluxos utilizando LangGraph.

A solução demonstra como um agente pode automatizar um processo de negócio, consultar informações externas, aplicar regras de validação e executar operações de forma estruturada.

Além da implementação funcional, o projeto reforça a importância de segurança, organização do código e testes no desenvolvimento de aplicações baseadas em agentes.

---

**Projeto desenvolvido como atividade prática do curso SCTech – Trilha de Inteligência Artificial.**