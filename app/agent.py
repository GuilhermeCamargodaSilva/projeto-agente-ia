
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END

from app.schemas import EstadoAgente


modelo = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)


def responder(estado: EstadoAgente):
    resposta = modelo.invoke(estado["mensagem"])

    return {
        "resposta": resposta.content
    }


grafo = StateGraph(EstadoAgente)

grafo.add_node("responder", responder)

grafo.add_edge(START, "responder")
grafo.add_edge("responder", END)

agente = grafo.compile()
