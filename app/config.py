"""Carregamento da configuração (variáveis de ambiente e arquivo .env)."""
import os
import re
from dataclasses import dataclass, field
from typing import Mapping, Optional

from dotenv import load_dotenv

from app.errors import ConfigError, CredencialAusenteError

MODELO_PADRAO = "gemini-3.5-flash"
TEMPERATURA_PADRAO = 0.2
MAX_TOKENS_PADRAO = 2048
TIMEOUT_PADRAO = 30.0
PLACEHOLDER_CHAVE = "coloque_sua_chave_aqui"


@dataclass(frozen=True)
class Config:
    # repr=False: a chave nunca aparece se o objeto for impresso ou registrado
    api_key: str = field(repr=False)
    model: str = MODELO_PADRAO
    temperature: float = TEMPERATURA_PADRAO
    max_output_tokens: int = MAX_TOKENS_PADRAO
    timeout: float = TIMEOUT_PADRAO


def _numero(env, nome, padrao, tipo, minimo, maximo=None):
    bruto = env.get(nome, "").strip()
    if not bruto:
        return padrao
    try:
        valor = tipo(bruto)
    except ValueError:
        raise ConfigError(f"{nome} deve ser um número válido (valor atual: '{bruto}').")
    if valor < minimo or (maximo is not None and valor > maximo):
        faixa = f"entre {minimo} e {maximo}" if maximo is not None else f"maior ou igual a {minimo}"
        raise ConfigError(f"{nome} deve estar {faixa} (valor atual: {valor}).")
    return valor


def carregar_config(env: Optional[Mapping[str, str]] = None) -> Config:
    """Monta a configuração. Se env for None, usa o .env e as variáveis do sistema."""
    if env is None:
        load_dotenv()
        env = os.environ

    chave = env.get("GEMINI_API_KEY", "").strip()
    if not chave or chave == PLACEHOLDER_CHAVE:
        raise CredencialAusenteError(
            "A chave da API não foi encontrada. Copie o arquivo .env.example para .env "
            "e preencha GEMINI_API_KEY."
        )

    modelo = env.get("GEMINI_MODEL", "").strip() or MODELO_PADRAO
    if not re.fullmatch(r"[A-Za-z0-9._-]+", modelo):
        raise ConfigError("GEMINI_MODEL contém caracteres inválidos.")

    return Config(
        api_key=chave,
        model=modelo,
        temperature=_numero(env, "GEMINI_TEMPERATURE", TEMPERATURA_PADRAO, float, 0.0, 2.0),
        max_output_tokens=_numero(env, "GEMINI_MAX_OUTPUT_TOKENS", MAX_TOKENS_PADRAO, int, 1),
        timeout=_numero(env, "GEMINI_TIMEOUT_SECONDS", TIMEOUT_PADRAO, float, 1.0),
    )
