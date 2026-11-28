
from fastapi import FastAPI
from pydantic import BaseModel

from app.agent import agente
from app.schemas import SolicitacaoCreditos


app = FastAPI(
    title="Agente de Créditos SaaS",
    description="Agente inteligente para gerenciamento de créditos de API.",
    version="1.0.0"
)


class RespostaAgente(BaseModel):
    status: str
    resposta: str
    empresa: str | None = None
    quantidade: int | None = None
    assinatura_id: int | None = None
    iteracoes: int = 0


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/solicitar-creditos", response_model=RespostaAgente)
def solicitar_creditos(pedido: SolicitacaoCreditos):
    estado_inicial = {
        "mensagem": (
            f"Adicionar {pedido.quantidade} créditos "
            f"para {pedido.empresa}. Motivo: {pedido.motivo}"
        ),
        "resposta": "",
        "empresa": pedido.empresa,
        "quantidade": pedido.quantidade,
        "motivo": pedido.motivo,
        "messages": [],
        "iteracoes": 0
    }

    try:
        resultado = agente.invoke(
            estado_inicial,
            config={"recursion_limit": 10}
        )

        return RespostaAgente(
            status=resultado.get("status", "erro"),
            resposta=resultado.get(
                "resposta",
                "Não foi possível concluir a solicitação."
            ),
            empresa=resultado.get("empresa"),
            quantidade=resultado.get("quantidade"),
            assinatura_id=resultado.get("assinatura_id"),
            iteracoes=resultado.get("iteracoes", 0)
        )

    except Exception:
        return RespostaAgente(
            status="erro",
            resposta="Ocorreu um erro interno ao processar a solicitação."
        )
