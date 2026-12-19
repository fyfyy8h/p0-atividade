"""Erros da aplicação.

"""


class ErroApp(Exception):
    """Base de todos os erros esperados da aplicação."""


class EntradaInvalidaError(ErroApp):
    """Texto vazio, grande demais ou arquivo ilegível."""


class ConfigError(ErroApp):
    """Configuração ausente ou com valor inválido."""


class CredencialAusenteError(ConfigError):
    """A chave da API não foi configurada."""


class CredencialInvalidaError(ErroApp):
    """A API recusou a chave (inválida, revogada ou sem permissão)."""


class LimiteExcedidoError(ErroApp):
    """Limite de uso da API atingido (HTTP 429)."""


class ServicoIndisponivelError(ErroApp):
    """A API está fora do ar ou com erro interno (HTTP 5xx)."""


class FalhaComunicacaoError(ErroApp):
    """Não foi possível conectar à API."""


class TempoEsgotadoError(ErroApp):
    """A API demorou mais que o tempo limite para responder."""


class RespostaInvalidaError(ErroApp):
    """Resposta vazia, bloqueada ou em formato inesperado."""
