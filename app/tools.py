
import httpx

API_URL = "http://localhost:8002"


def consultar_empresas(nome: str):
    resposta = httpx.get(
        f"{API_URL}/empresas",
        params={"nome": nome},
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()

def consultar_assinatura(empresa_id: int):
    resposta = httpx.get(
        f"{API_URL}/assinaturas/{empresa_id}",
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()

def adicionar_creditos(assinatura_id: int, quantidade: int, motivo: str):
    resposta = httpx.post(
        f"{API_URL}/assinaturas/{assinatura_id}/creditos",
        json={
            "quantidade": quantidade,
            "motivo": motivo
        },
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()