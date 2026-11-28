
from typing import TypedDict, NotRequired
from pydantic import BaseModel, Field


class EstadoAgente(TypedDict):
    mensagem: str
    resposta: str

    empresa: NotRequired[str]
    quantidade: NotRequired[int]
    motivo: NotRequired[str]

    empresa_id: NotRequired[int]
    assinatura_id: NotRequired[int]

    status: NotRequired[str]
    status_assinatura: NotRequired[str]

    saldo: NotRequired[int]


class SolicitacaoCreditos(BaseModel):
    empresa: str = Field(min_length=2)
    quantidade: int = Field(gt=0, le=3000)
    motivo: str = Field(min_length=5)
