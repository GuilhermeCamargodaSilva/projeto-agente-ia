
import os

import httpx
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8002")
TIMEOUT = 10


class ErroIntegracaoAPI(Exception):
    """Erro controlado na comunicação com a API SaaS."""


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


def consultar_empresas(nome: str):
    return fazer_requisicao(
        "GET",
        "/empresas",
        params={"nome": nome}
    )


def consultar_assinatura(empresa_id: int):
    return fazer_requisicao(
        "GET",
        f"/assinaturas/{empresa_id}"
    )


def adicionar_creditos(
    assinatura_id: int,
    quantidade: int,
    motivo: str
):
    return fazer_requisicao(
        "POST",
        f"/assinaturas/{assinatura_id}/creditos",
        json={
            "quantidade": quantidade,
            "motivo": motivo
        }
    )
