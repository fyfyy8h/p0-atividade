import pytest

from app.config import MODELO_PADRAO, Config, carregar_config
from app.errors import ConfigError, CredencialAusenteError
from app.prompt import montar_payload


def test_config_padrao():
    cfg = carregar_config({"GEMINI_API_KEY": "chave-falsa"})
    assert cfg.model == MODELO_PADRAO
    assert cfg.temperature == 0.2
    assert cfg.max_output_tokens == 2048
    assert cfg.timeout == 30.0


def test_config_sobrescreve_parametros():
    cfg = carregar_config(
        {
            "GEMINI_API_KEY": "chave-falsa",
            "GEMINI_MODEL": "outro-modelo",
            "GEMINI_TEMPERATURE": "0.7",
            "GEMINI_MAX_OUTPUT_TOKENS": "500",
            "GEMINI_TIMEOUT_SECONDS": "10",
        }
    )
    assert (cfg.model, cfg.temperature, cfg.max_output_tokens, cfg.timeout) == (
        "outro-modelo",
        0.7,
        500,
        10.0,
    )


@pytest.mark.parametrize("env", [{}, {"GEMINI_API_KEY": ""}, {"GEMINI_API_KEY": "coloque_sua_chave_aqui"}])
def test_credencial_ausente(env):
    with pytest.raises(CredencialAusenteError):
        carregar_config(env)


@pytest.mark.parametrize(
    "extra",
    [
        {"GEMINI_TEMPERATURE": "abc"},
        {"GEMINI_TEMPERATURE": "5"},
        {"GEMINI_MAX_OUTPUT_TOKENS": "0"},
        {"GEMINI_TIMEOUT_SECONDS": "-1"},
        {"GEMINI_MODEL": "modelo/com barra"},
    ],
)
def test_config_invalida(extra):
    with pytest.raises(ConfigError):
        carregar_config({"GEMINI_API_KEY": "chave-falsa", **extra})


def test_chave_nao_aparece_no_repr():
    cfg = Config(api_key="segredo-123")
    assert "segredo-123" not in repr(cfg)


def test_payload_contem_texto_e_parametros_sem_a_chave():
    cfg = Config(api_key="segredo-123", temperature=0.5, max_output_tokens=300)
    payload = montar_payload("discussão sobre prazo", cfg)
    assert "discussão sobre prazo" in payload["contents"][0]["parts"][0]["text"]
    assert payload["generationConfig"]["temperature"] == 0.5
    assert payload["generationConfig"]["maxOutputTokens"] == 300
    assert payload["generationConfig"]["responseMimeType"] == "application/json"
    assert "segredo-123" not in str(payload)
