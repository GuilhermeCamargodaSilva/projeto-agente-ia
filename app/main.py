
from langchain_ollama import ChatOllama

modelo = ChatOllama(
    model="llama3.2:1b",
    temperature=0
)

resposta = modelo.invoke("Explique em uma frase o que é inteligência artificial.")

print(resposta.content)
