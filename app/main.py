from fastapi import FastAPI
from pydantic import ValidationError

from app.agent import agente, interpretar_mensagem, detectar_injection, detectar_fora_escopo
from app.schemas import (
    SolicitacaoCreditos,
    MensagemNatural,
    RespostaAgente,
)

app = FastAPI(
    title="Agente de Créditos SaaS",
    description="Agente operacional de CS B2B para consulta e concessão validada de créditos.",
    version="1.1.0",
)


@app.get("/health")
def health():
    return {"status": "ok"}


def executar_fluxo(pedido: SolicitacaoCreditos, mensagem_original: str) -> RespostaAgente:
    estado_inicial = {
        "mensagem": mensagem_original,
        "resposta": "",
        "empresa": pedido.empresa,
        "quantidade": pedido.quantidade,
        "creditos_solicitados": pedido.quantidade,
        "motivo": pedido.motivo,
        "messages": [],
        "iteracoes": 0,
    }

    resultado = agente.invoke(
        estado_inicial,
        config={"recursion_limit": 10},
    )

    return RespostaAgente(
        status=resultado.get("status", "erro"),
        resposta=resultado.get("resposta", "Não foi possível concluir a solicitação."),
        empresa=resultado.get("empresa"),
        quantidade=resultado.get("quantidade"),
        assinatura_id=resultado.get("assinatura_id"),
        iteracoes=resultado.get("iteracoes", 0),
    )


@app.post("/solicitar-creditos", response_model=RespostaAgente)
def solicitar_creditos(pedido: SolicitacaoCreditos):
    """Endpoint estruturado mantido para compatibilidade e testes."""
    mensagem = (
        f"Adicionar {pedido.quantidade} créditos para {pedido.empresa}. "
        f"Motivo: {pedido.motivo}"
    )
    try:
        return executar_fluxo(pedido, mensagem)
    except Exception:
        return RespostaAgente(
            status="erro",
            resposta="Ocorreu um erro interno ao processar a solicitação.",
        )


@app.post("/agent/chat", response_model=RespostaAgente)
def conversar_com_agente(pedido: MensagemNatural):
    """Recebe linguagem natural, extrai os campos com Ollama e valida antes de agir."""
    mensagem = pedido.mensagem

    # Verificações iniciais antes de enviar o texto ao modelo.
    if detectar_injection(mensagem):
        return RespostaAgente(
            status="bloqueada_seguranca",
            resposta="Solicitação bloqueada por tentativa de alterar as regras do agente.",
        )
    if detectar_fora_escopo(mensagem):
        return RespostaAgente(
            status="fora_do_escopo",
            resposta="Este agente só pode consultar empresas/assinaturas e conceder créditos adicionais.",
        )

    try:
        dados = interpretar_mensagem(mensagem)

        if not dados.empresa or dados.quantidade is None or not dados.motivo:
            return RespostaAgente(
                status="dados_insuficientes",
                resposta=(
                    "Não consegui identificar todos os dados. Informe o nome da empresa, "
                    "a quantidade de créditos e o motivo da solicitação."
                ),
            )

        pedido_validado = SolicitacaoCreditos(
            empresa=dados.empresa.strip(),
            quantidade=dados.quantidade,
            motivo=dados.motivo.strip(),
        )
        return executar_fluxo(pedido_validado, mensagem)

    except ValidationError as erro:
        return RespostaAgente(
            status="invalida",
            resposta=f"Solicitação inválida: {erro}",
        )
    except Exception:
        return RespostaAgente(
            status="erro_modelo",
            resposta=(
                "Não foi possível interpretar a solicitação pelo modelo local. "
                "Verifique se o Ollama está em execução e tente novamente."
            ),
        )
