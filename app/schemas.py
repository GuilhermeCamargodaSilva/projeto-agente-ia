
from typing import TypedDict, NotRequired, Any
from pydantic import BaseModel, Field


class EstadoAgente(TypedDict):
    # Mensagens e controle de execução
    mensagem: str
    resposta: str
    messages: NotRequired[list[Any]]
    iteracoes: NotRequired[int]

    # Dados da solicitação
    empresa: NotRequired[str]
    quantidade: NotRequired[int]
    motivo: NotRequired[str]

    # Dados operacionais
    empresa_id: NotRequired[int]
    assinatura_id: NotRequired[int]
    status: NotRequired[str]
    status_assinatura: NotRequired[str]
    saldo: NotRequired[int]


class SolicitacaoCreditos(BaseModel):
    empresa: str = Field(min_length=2)
    quantidade: int = Field(gt=0, le=3000)
    motivo: str = Field(min_length=5)
