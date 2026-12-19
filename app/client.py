"""Chamada REST ao Gemini e tradução dos erros de comunicação."""
import logging
import time

import requests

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

URL_BASE = "https://generativelanguage.googleapis.com/v1beta"
log = logging.getLogger(__name__)


def _mensagem_da_api(resposta) -> str:
    try:
        return str(resposta.json().get("error", {}).get("message", ""))
    except (ValueError, AttributeError):
        return ""


def _verificar_status(resposta) -> None:
    status = resposta.status_code
    if status == 200:
        return
    if status == 400 and "api key" in _mensagem_da_api(resposta).lower():
        raise CredencialInvalidaError(
            "A API recusou a chave. Verifique GEMINI_API_KEY no arquivo .env "
            "(a chave pode estar errada ou ter sido revogada)."
        )
    if status in (401, 403):
        raise CredencialInvalidaError(
            f"A API negou o acesso (HTTP {status}). Verifique se a chave é válida e tem permissão."
        )
    if status == 404:
        raise ErroApp(
            "Modelo não encontrado. Confira o valor de GEMINI_MODEL na documentação do Gemini."
        )
    if status == 429:
        raise LimiteExcedidoError(
            "O limite de uso da API foi atingido. Aguarde alguns instantes e tente novamente."
        )
    if 500 <= status <= 599:
        raise ServicoIndisponivelError(
            f"O serviço do Gemini está indisponível no momento (HTTP {status}). Tente novamente mais tarde."
        )
    raise ErroApp(f"A API recusou a solicitação (HTTP {status}). Verifique as configurações.")


def chamar_gemini(payload: dict, config: Config) -> dict:
    """Envia a solicitação e devolve o JSON da resposta. A chave vai só no cabeçalho."""
    url = f"{URL_BASE}/models/{config.model}:generateContent"
    cabecalhos = {"x-goog-api-key": config.api_key, "Content-Type": "application/json"}
    inicio = time.monotonic()
    try:
        resposta = requests.post(url, headers=cabecalhos, json=payload, timeout=config.timeout)
    except requests.Timeout:
        raise TempoEsgotadoError(
            f"A API não respondeu em {config.timeout:g} segundos. "
            "Tente novamente ou aumente GEMINI_TIMEOUT_SECONDS."
        )
    except requests.RequestException:
        raise FalhaComunicacaoError(
            "Não foi possível conectar à API. Verifique sua conexão com a internet."
        )

    log.info(
        "modelo=%s status=%s latencia=%.2fs",
        config.model,
        resposta.status_code,
        time.monotonic() - inicio,
    )
    _verificar_status(resposta)
    try:
        return resposta.json()
    except ValueError:
        raise RespostaInvalidaError("A API devolveu uma resposta que não está em formato JSON.")
