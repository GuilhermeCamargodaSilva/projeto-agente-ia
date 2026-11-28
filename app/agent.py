
from langgraph.graph import StateGraph, START, END

from app.schemas import EstadoAgente, SolicitacaoCreditos
from app.tools import (
    consultar_empresas,
    consultar_assinatura,
    adicionar_creditos as executar_adicao_creditos
)


def validar_solicitacao(estado: EstadoAgente):
    try:
        pedido = SolicitacaoCreditos(
            empresa=estado["empresa"],
            quantidade=estado["quantidade"],
            motivo=estado["motivo"]
        )

        return {
            "empresa": pedido.empresa,
            "quantidade": pedido.quantidade,
            "motivo": pedido.motivo,
            "status": "valida"
        }

    except Exception as erro:
        return {
            "resposta": f"Solicitação inválida: {erro}",
            "status": "invalida"
        }


def buscar_empresa(estado: EstadoAgente):
    try:
        empresas = consultar_empresas(estado["empresa"])

        if not empresas:
            return {
                "resposta": "Empresa não encontrada.",
                "status": "empresa_nao_encontrada"
            }

        if len(empresas) > 1:
            return {
                "resposta": (
                    "Encontramos mais de uma empresa. "
                    "Informe um nome mais específico."
                ),
                "status": "empresa_ambigua"
            }

        empresa = empresas[0]

        return {
            "empresa_id": empresa["id"],
            "empresa": empresa["nome_fantasia"],
            "status": "empresa_encontrada"
        }

    except Exception as erro:
        return {
            "resposta": f"Erro ao consultar empresa: {erro}",
            "status": "erro_api"
        }


def buscar_assinatura(estado: EstadoAgente):
    try:
        assinaturas = consultar_assinatura(estado["empresa_id"])

        # Confirma que a assinatura pertence à empresa encontrada.
        assinaturas = [
            assinatura
            for assinatura in assinaturas
            if assinatura["empresa_id"] == estado["empresa_id"]
        ]

        if not assinaturas:
            return {
                "resposta": "Assinatura não encontrada para esta empresa.",
                "status": "assinatura_nao_encontrada"
            }

        if len(assinaturas) > 1:
            return {
                "resposta": (
                    "Mais de uma assinatura foi encontrada. "
                    "É necessário identificar a assinatura correta."
                ),
                "status": "assinatura_ambigua"
            }

        assinatura = assinaturas[0]

        status_assinatura = assinatura["status"]
        saldo = assinatura["saldo_creditos_api"]

        if status_assinatura != "ATIVA":
            return {
                "assinatura_id": assinatura["id"],
                "status_assinatura": status_assinatura,
                "saldo": saldo,
                "resposta": "A assinatura não está ativa. Operação não permitida.",
                "status": "assinatura_inativa"
            }

        if saldo <= 0:
            return {
                "assinatura_id": assinatura["id"],
                "status_assinatura": status_assinatura,
                "saldo": saldo,
                "resposta": "A assinatura não possui saldo disponível.",
                "status": "saldo_zerado"
            }

        return {
            "assinatura_id": assinatura["id"],
            "status_assinatura": status_assinatura,
            "saldo": saldo,
            "status": "assinatura_apta"
        }

    except Exception as erro:
        return {
            "resposta": f"Erro ao consultar assinatura: {erro}",
            "status": "erro_api"
        }


def adicionar_creditos_node(estado: EstadoAgente):
    try:
        resultado = executar_adicao_creditos(
            assinatura_id=estado["assinatura_id"],
            quantidade=estado["quantidade"],
            motivo=estado["motivo"]
        )

        return {
            "resposta": (
                f"Créditos adicionados com sucesso para {estado['empresa']}. "
                f"Quantidade: {estado['quantidade']}. "
                f"Saldo anterior: {estado['saldo']}. "
                f"Retorno da API: {resultado}"
            ),
            "status": "creditos_adicionados"
        }

    except Exception as erro:
        return {
            "resposta": f"Erro ao adicionar créditos: {erro}",
            "status": "erro_ao_adicionar"
        }


def decidir_validacao(estado: EstadoAgente):
    if estado["status"] == "valida":
        return "buscar_empresa"

    return END


def decidir_empresa(estado: EstadoAgente):
    if estado["status"] == "empresa_encontrada":
        return "buscar_assinatura"

    return END


def decidir_assinatura(estado: EstadoAgente):
    if estado["status"] == "assinatura_apta":
        return "adicionar_creditos"

    return END


grafo = StateGraph(EstadoAgente)

grafo.add_node("validar", validar_solicitacao)
grafo.add_node("buscar_empresa", buscar_empresa)
grafo.add_node("buscar_assinatura", buscar_assinatura)
grafo.add_node("adicionar_creditos", adicionar_creditos_node)

grafo.add_edge(START, "validar")

grafo.add_conditional_edges(
    "validar",
    decidir_validacao,
    {
        "buscar_empresa": "buscar_empresa",
        END: END
    }
)

grafo.add_conditional_edges(
    "buscar_empresa",
    decidir_empresa,
    {
        "buscar_assinatura": "buscar_assinatura",
        END: END
    }
)

grafo.add_conditional_edges(
    "buscar_assinatura",
    decidir_assinatura,
    {
        "adicionar_creditos": "adicionar_creditos",
        END: END
    }
)

grafo.add_edge("adicionar_creditos", END)

agente = grafo.compile()
