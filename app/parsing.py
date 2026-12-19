"""Interpretação da resposta do Gemini."""
import json
import re
from dataclasses import dataclass
from typing import List

from app.errors import RespostaInvalidaError


@dataclass(frozen=True)
class Resultado:
    palavras_chave: List[str]
    resumo: str


def extrair_texto(resposta: dict) -> str:
    """Extrai o texto gerado de dentro da estrutura devolvida pela API."""
    bloqueio = (resposta.get("promptFeedback") or {}).get("blockReason")
    if bloqueio:
        raise RespostaInvalidaError(
            "A API bloqueou o conteúdo enviado. Tente reformular ou reduzir o texto."
        )

    candidatos = resposta.get("candidates") or []
    if not candidatos or not isinstance(candidatos[0], dict):
        raise RespostaInvalidaError("A API não devolveu nenhuma resposta.")
    candidato = candidatos[0]

    if candidato.get("finishReason") == "MAX_TOKENS":
        raise RespostaInvalidaError(
            "A resposta foi cortada pelo limite de tokens. "
            "Aumente GEMINI_MAX_OUTPUT_TOKENS no arquivo .env."
        )

    partes = (candidato.get("content") or {}).get("parts") or []
    texto = "".join(
        p.get("text", "") for p in partes if isinstance(p, dict) and not p.get("thought")
    ).strip()
    if not texto:
        raise RespostaInvalidaError("A API devolveu uma resposta vazia.")
    return texto


def _remover_cercas(texto: str) -> str:
    """Remove ```json ... ``` caso o modelo envolva a resposta em bloco de código."""
    return re.sub(r"^```(?:json)?\s*|\s*```$", "", texto.strip(), flags=re.IGNORECASE)


def interpretar_resultado(texto: str) -> Resultado:
    """Converte o texto em Resultado, validando o formato esperado."""
    try:
        dados = json.loads(_remover_cercas(texto))
    except json.JSONDecodeError:
        raise RespostaInvalidaError("A resposta do modelo não está no formato esperado (JSON).")

    if not isinstance(dados, dict):
        raise RespostaInvalidaError("A resposta do modelo não está no formato esperado.")

    palavras = dados.get("palavras_chave")
    resumo = dados.get("resumo")

    if not isinstance(palavras, list):
        raise RespostaInvalidaError("A resposta não trouxe a lista de palavras-chave.")
    palavras = [p.strip() for p in palavras if isinstance(p, str) and p.strip()]
    if not palavras:
        raise RespostaInvalidaError("A lista de palavras-chave veio vazia.")

    if not isinstance(resumo, str) or not resumo.strip():
        raise RespostaInvalidaError("A resposta não trouxe o resumo.")

    return Resultado(palavras_chave=palavras, resumo=resumo.strip())
