
from typing import TypedDict
from pydantic import BaseModel, Field


class EstadoAgente(TypedDict):
    mensagem: str
    resposta: str


class SolicitacaoCreditos(BaseModel):
    empresa: str = Field(min_length=2)
    quantidade: int = Field(gt=0, le=3000)
    motivo: str = Field(min_length=5)
