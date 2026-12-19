"""Captura e validação da entrada de texto."""
from pathlib import Path
from typing import Callable

from app.errors import EntradaInvalidaError

MAX_CARACTERES = 20000
MARCADOR_FIM = "FIM"


def ler_terminal(leitor: Callable[[], str] = input, saida: Callable[[str], None] = print) -> str:
    """Lê várias linhas do terminal até o usuário digitar FIM (ou Ctrl+Z e Enter no Windows)."""
    saida(
        "Cole o texto da discussão. Quando terminar, digite "
        f"{MARCADOR_FIM} em uma linha sozinha e pressione Enter."
    )
    linhas = []
    while True:
        try:
            linha = leitor()
        except EOFError:
            break
        if linha.strip().upper() == MARCADOR_FIM:
            break
        linhas.append(linha)
    return "\n".join(linhas)


def ler_arquivo(caminho: str) -> str:
    """Lê um arquivo de texto (UTF-8)."""
    try:
        return Path(caminho).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise EntradaInvalidaError(f"Arquivo não encontrado: {caminho}")
    except UnicodeDecodeError:
        raise EntradaInvalidaError(
            "Não consegui ler o arquivo. Salve-o com codificação UTF-8 e tente de novo."
        )
    except OSError:
        raise EntradaInvalidaError(f"Não foi possível abrir o arquivo: {caminho}")


def validar_entrada(texto: str) -> str:
    """Remove espaços nas pontas e impede envio de texto vazio ou grande demais."""
    limpo = (texto or "").strip()
    if not limpo:
        raise EntradaInvalidaError(
            "O texto está vazio. Informe a discussão que deseja analisar."
        )
    if len(limpo) > MAX_CARACTERES:
        raise EntradaInvalidaError(
            f"O texto tem {len(limpo)} caracteres e o limite é {MAX_CARACTERES}. "
            "Divida o texto em partes menores."
        )
    return limpo
