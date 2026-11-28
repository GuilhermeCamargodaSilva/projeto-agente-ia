
import os

import httpx
from dotenv import load_dotenv
from langchain_core.tools import tool
from pydantic import BaseModel, Field

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8002")
TIMEOUT = 10


class ErroIntegracaoAPI(Exception):
    """Erro controlado na comunicação com a API SaaS."""


class ConsultarEmpresasInput(BaseModel):
    nome: str = Field(
        min_length=2,
        description="Nome ou parte do nome da empresa."
    )


class ConsultarAssinaturaInput(BaseModel):
    empresa_id: int = Field(
        gt=0,
        description="Identificador numérico da empresa."
    )


class AdicionarCreditosInput(BaseModel):
    assinatura_id: int = Field(
        gt=0,
        description="Identificador da assinatura."
    )
    quantidade: int = Field(
        gt=0,
        le=3000,
        description="Quantidade de créditos, entre 1 e 3000."
    )
    motivo: str = Field(
        min_length=5,
        description="Justificativa para a concessão dos créditos."
    )


def fazer_requisicao(metodo: str, endpoint: str, **kwargs):
    try:
        resposta = httpx.request(
            metodo,
            f"{API_URL}{endpoint}",
            timeout=TIMEOUT,
            **kwargs
        )
        resposta.raise_for_status()
        return resposta.json()

    except httpx.TimeoutException:
        raise ErroIntegracaoAPI(
            "A API demorou demais para responder."
        )

    except httpx.ConnectError:
        raise ErroIntegracaoAPI(
            "Não foi possível conectar à API SaaS."
        )

    except httpx.HTTPStatusError as erro:
        codigo = erro.response.status_code
        raise ErroIntegracaoAPI(
            f"A API SaaS retornou um erro HTTP {codigo}."
        )

    except httpx.RequestError:
        raise ErroIntegracaoAPI(
            "Ocorreu um erro na comunicação com a API SaaS."
        )

    except ValueError:
        raise ErroIntegracaoAPI(
            "A API retornou uma resposta inválida."
        )


@tool(args_schema=ConsultarEmpresasInput)
def consultar_empresas(nome: str):
    """Consulta empresas cadastradas na API SaaS pelo nome."""
    return fazer_requisicao(
        "GET",
        "/empresas",
        params={"nome": nome}
    )


@tool(args_schema=ConsultarAssinaturaInput)
def consultar_assinatura(empresa_id: int):
    """Consulta as assinaturas vinculadas a uma empresa."""
    return fazer_requisicao(
        "GET",
        f"/assinaturas/{empresa_id}"
    )


@tool(args_schema=AdicionarCreditosInput)
def adicionar_creditos(
    assinatura_id: int,
    quantidade: int,
    motivo: str
):
    """Adiciona créditos a uma assinatura na API SaaS."""
    return fazer_requisicao(
        "POST",
        f"/assinaturas/{assinatura_id}/creditos",
        json={
            "quantidade": quantidade,
            "motivo": motivo
        }
    )
