"""Apresentação do resultado ao usuário."""
from app.parsing import Resultado


def formatar_resultado(resultado: Resultado) -> str:
    linhas = ["", "Palavras-chave:"]
    linhas += [f"  - {p}" for p in resultado.palavras_chave]
    linhas += ["", f"Resumo: {resultado.resumo}", ""]
    return "\n".join(linhas)
