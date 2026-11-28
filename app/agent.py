
from schemas import EstadoAgente
from langchain_ollama import ChatOllama

modelo = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)

resposta = modelo.invoke("Diga olá em português.")

print(resposta.content)

def responder(estado):
    resposta = modelo.invoke(estado["mensagem"])

    return {
        "resposta": resposta.content
    }

from langgraph.graph import StateGraph, START, END

grafo = StateGraph(EstadoAgente)

grafo.add_node("responder", responder)

grafo.add_edge(START, "responder")
grafo.add_edge("responder", END)

agente = grafo.compile()

resultado = agente.invoke({
    "mensagem": "Explique o que é um agente de IA.",
    "resposta": ""
})

print(resultado["resposta"])