from typing import Any, NotRequired, TypedDict

from pydantic import BaseModel, Field


class EstadoAgente(TypedDict):
    mensagem: str
    resposta: str
    messages: NotRequired[list[Any]]
    iteracoes: NotRequired[int]

    # Dados extraídos da solicitação
    empresa: NotRequired[str]
    quantidade: NotRequired[int]
    motivo: NotRequired[str]

    # Dados operacionais
    empresa_id: NotRequired[int]
    assinatura_id: NotRequired[int]
    status: NotRequired[str]
    status_assinatura: NotRequired[str]
    saldo: NotRequired[int]
    saldo_atual: NotRequired[int]
    creditos_solicitados: NotRequired[int]


class SolicitacaoCreditos(BaseModel):
    empresa: str = Field(min_length=2)
    quantidade: int = Field(gt=0, le=3000)
    motivo: str = Field(min_length=5)


class InterpretacaoSolicitacao(BaseModel):
    """Campos que o modelo deve extrair da mensagem; podem faltar."""
    empresa: str | None = None
    quantidade: int | None = None
    motivo: str | None = None


class MensagemNatural(BaseModel):
    mensagem: str = Field(min_length=10, max_length=2000)


class RespostaAgente(BaseModel):
    status: str
    resposta: str
    empresa: str | None = None
    quantidade: int | None = None
    assinatura_id: int | None = None
    iteracoes: int = 0
