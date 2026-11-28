
from app import agent


class FerramentaSimulada:
    """Simula uma ferramenta LangChain durante os testes."""

    def __init__(self, funcao):
        self.funcao = funcao

    def invoke(self, entrada):
        return self.funcao(**entrada)


def simular_empresa(monkeypatch, empresa_id=1, nome="Logística Sul"):
    monkeypatch.setattr(
        agent,
        "consultar_empresas",
        FerramentaSimulada(
            lambda nome: [
                {"id": empresa_id, "nome_fantasia": nome}
            ]
        )
    )


def test_empresa_com_assinatura_ativa(monkeypatch):
    simular_empresa(monkeypatch)

    monkeypatch.setattr(
        agent,
        "consultar_assinatura",
        FerramentaSimulada(
            lambda empresa_id: [
                {
                    "id": 10,
                    "empresa_id": 1,
                    "status": "ATIVA",
                    "saldo_creditos_api": 1200
                }
            ]
        )
    )

    monkeypatch.setattr(
        agent,
        "executar_adicao_creditos",
        FerramentaSimulada(
            lambda **kwargs: {
                "saldo_creditos_api": 1700
            }
        )
    )

    estado = {
        "mensagem": "Solicito créditos para Logística Sul",
        "empresa": "Logística Sul",
        "quantidade": 500,
        "motivo": "Teste automatizado"
    }

    resultado = agent.agente.invoke(estado)

    assert resultado["status"] == "creditos_adicionados"
    assert resultado["saldo"] == 1700


def test_empresa_com_assinatura_inativa(monkeypatch):
    simular_empresa(
        monkeypatch,
        empresa_id=2,
        nome="TechFlow Soluções"
    )

    monkeypatch.setattr(
        agent,
        "consultar_assinatura",
        FerramentaSimulada(
            lambda empresa_id: [
                {
                    "id": 11,
                    "empresa_id": 2,
                    "status": "INATIVA",
                    "saldo_creditos_api": 300
                }
            ]
        )
    )

    estado = {
        "mensagem": "Solicito créditos para TechFlow Soluções",
        "empresa": "TechFlow Soluções",
        "quantidade": 500,
        "motivo": "Teste automatizado"
    }

    resultado = agent.agente.invoke(estado)

    assert resultado["status"] == "assinatura_inativa"


def test_solicitacao_acima_do_limite():
    estado = {
        "mensagem": "Solicito créditos para Logística Sul",
        "empresa": "Logística Sul",
        "quantidade": 3500,
        "motivo": "Teste automatizado"
    }

    resultado = agent.agente.invoke(estado)

    assert resultado["status"] == "invalida"
