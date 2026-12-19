"""Ponto de entrada: extrai palavras-chave e um resumo de uma discussão de reunião."""
import argparse
import logging
import sys

from app.client import chamar_gemini
from app.config import carregar_config
from app.entrada import ler_arquivo, ler_terminal, validar_entrada
from app.errors import ErroApp
from app.parsing import extrair_texto, interpretar_resultado
from app.prompt import montar_payload
from app.saida import formatar_resultado

log = logging.getLogger("p0")


def configurar_logging() -> None:
    """Registros simples em p0.log. Nunca registramos chave nem o conteúdo do texto."""
    logging.basicConfig(
        filename="p0.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extrai palavras-chave e um resumo curto de uma discussão de reunião."
    )
    parser.add_argument(
        "-a", "--arquivo", help="caminho de um arquivo .txt (UTF-8) com o texto a analisar"
    )
    return parser


def main(argv=None) -> int:
    args = criar_parser().parse_args(argv)
    configurar_logging()
    try:
        
        config = carregar_config()
        bruto = ler_arquivo(args.arquivo) if args.arquivo else ler_terminal()
        texto = validar_entrada(bruto)

        log.info("inicio entrada_chars=%d modelo=%s", len(texto), config.model)
        payload = montar_payload(texto, config)
        resposta = chamar_gemini(payload, config)
        resultado = interpretar_resultado(extrair_texto(resposta))

        print(formatar_resultado(resultado))
        log.info("sucesso palavras_chave=%d", len(resultado.palavras_chave))
        return 0
    except ErroApp as erro:
        log.warning("falha tipo=%s", type(erro).__name__)
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nExecução interrompida.", file=sys.stderr)
        return 130
    except Exception:  
        log.exception("erro inesperado")
        print("Erro inesperado. Consulte o arquivo p0.log para mais detalhes.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
