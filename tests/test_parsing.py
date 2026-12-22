import json

import pytest

from app.errors import RespostaInvalidaError
from app.parsing import extrair_texto, interpretar_resultado
from app.saida import formatar_resultado


def _resposta(texto, finish="STOP"):
    return {"candidates": [{"content": {"parts": [{"text": texto}]}, "finishReason": finish}]}


JSON_OK = json.dumps(
    {"palavras_chave": ["prazo do projeto", " orçamento "], "resumo": "Equipe discutiu prazo e orçamento."},
    ensure_ascii=False,
)


def test_resposta_valida_vira_resultado():
    r = interpretar_resultado(extrair_texto(_resposta(JSON_OK)))
    assert r.palavras_chave == ["prazo do projeto", "orçamento"]
    assert r.resumo == "Equipe discutiu prazo e orçamento."


def test_json_dentro_de_bloco_de_codigo():
    r = interpretar_resultado("```json\n" + JSON_OK + "\n```")
    assert len(r.palavras_chave) == 2


def test_formatacao_da_saida():
    r = interpretar_resultado(JSON_OK)
    saida = formatar_resultado(r)
    assert "Palavras-chave:" in saida
    assert "  - prazo do projeto" in saida
    assert "Resumo: Equipe discutiu prazo e orçamento." in saida


@pytest.mark.parametrize(
    "resposta",
    [
        {},
        {"candidates": []},
        {"candidates": [{"content": {"parts": []}}]},
        {"candidates": [{"content": {"parts": [{"text": "   "}]}}]},
        {"promptFeedback": {"blockReason": "SAFETY"}},
        {"candidates": [{"content": {"parts": [{"text": "{"}]}, "finishReason": "MAX_TOKENS"}]},
    ],
)
def test_extrair_texto_rejeita_respostas_ruins(resposta):
    with pytest.raises(RespostaInvalidaError):
        extrair_texto(resposta)


@pytest.mark.parametrize(
    "texto",
    [
        "isto não é json",
        "[1, 2, 3]",
        json.dumps({"resumo": "sem palavras"}),
        json.dumps({"palavras_chave": [], "resumo": "lista vazia"}),
        json.dumps({"palavras_chave": ["a"], "resumo": ""}),
        json.dumps({"palavras_chave": "texto", "resumo": "tipo errado"}),
    ],
)
def test_interpretar_rejeita_formato_inesperado(texto):
    with pytest.raises(RespostaInvalidaError):
        interpretar_resultado(texto)
