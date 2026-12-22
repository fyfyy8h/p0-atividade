import pytest
import requests

from app import client
from app.config import Config
from app.errors import (
    CredencialInvalidaError,
    ErroApp,
    FalhaComunicacaoError,
    LimiteExcedidoError,
    RespostaInvalidaError,
    ServicoIndisponivelError,
    TempoEsgotadoError,
)

CHAVE = "chave-falsa-123"


def cfg():
    return Config(api_key=CHAVE, model="modelo-teste", timeout=5.0)


class RespostaFalsa:
    def __init__(self, status_code=200, corpo=None):
        self.status_code = status_code
        self._corpo = corpo

    def json(self):
        if self._corpo is None:
            raise ValueError("sem json")
        return self._corpo


def simular(monkeypatch, resposta=None, erro=None):
    chamadas = []

    def post_falso(url, **kwargs):
        chamadas.append((url, kwargs))
        if erro:
            raise erro
        return resposta

    monkeypatch.setattr(client.requests, "post", post_falso)
    return chamadas


def test_sucesso_envia_chave_so_no_cabecalho(monkeypatch):
    chamadas = simular(monkeypatch, RespostaFalsa(200, {"ok": True}))
    assert client.chamar_gemini({"x": 1}, cfg()) == {"ok": True}
    url, kwargs = chamadas[0]
    assert "modelo-teste:generateContent" in url
    assert CHAVE not in url
    assert kwargs["headers"]["x-goog-api-key"] == CHAVE
    assert kwargs["timeout"] == 5.0


@pytest.mark.parametrize(
    "status, corpo, excecao",
    [
        (400, {"error": {"message": "API key not valid. Please pass a valid API key."}}, CredencialInvalidaError),
        (401, None, CredencialInvalidaError),
        (403, None, CredencialInvalidaError),
        (404, None, ErroApp),
        (429, None, LimiteExcedidoError),
        (500, None, ServicoIndisponivelError),
        (503, None, ServicoIndisponivelError),
        (418, None, ErroApp),
    ],
)
def test_status_http_vira_erro_amigavel(monkeypatch, status, corpo, excecao):
    simular(monkeypatch, RespostaFalsa(status, corpo))
    with pytest.raises(excecao) as info:
        client.chamar_gemini({}, cfg())
    assert CHAVE not in str(info.value)


def test_timeout(monkeypatch):
    simular(monkeypatch, erro=requests.Timeout())
    with pytest.raises(TempoEsgotadoError):
        client.chamar_gemini({}, cfg())


def test_falha_de_conexao(monkeypatch):
    simular(monkeypatch, erro=requests.ConnectionError())
    with pytest.raises(FalhaComunicacaoError):
        client.chamar_gemini({}, cfg())


def test_resposta_200_sem_json(monkeypatch):
    simular(monkeypatch, RespostaFalsa(200, None))
    with pytest.raises(RespostaInvalidaError):
        client.chamar_gemini({}, cfg())
