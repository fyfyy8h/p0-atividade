import pytest

from app.entrada import MAX_CARACTERES, ler_arquivo, ler_terminal, validar_entrada
from app.errors import EntradaInvalidaError


def test_entrada_valida_remove_espacos():
    assert validar_entrada("  prazo do projeto  \n") == "prazo do projeto"


@pytest.mark.parametrize("texto", ["", "   ", "\n\n\t", None])
def test_entrada_vazia_e_bloqueada(texto):
    with pytest.raises(EntradaInvalidaError):
        validar_entrada(texto)


def test_entrada_grande_demais_e_bloqueada():
    with pytest.raises(EntradaInvalidaError):
        validar_entrada("a" * (MAX_CARACTERES + 1))


def test_ler_terminal_para_no_marcador_fim():
    linhas = iter(["primeira linha", "", "segunda linha", "fim", "ignorada"])
    texto = ler_terminal(leitor=lambda: next(linhas), saida=lambda _: None)
    assert texto == "primeira linha\n\nsegunda linha"


def test_ler_terminal_aceita_fim_por_eof():
    linhas = iter(["so uma linha"])

    def leitor():
        try:
            return next(linhas)
        except StopIteration:
            raise EOFError

    assert ler_terminal(leitor=leitor, saida=lambda _: None) == "so uma linha"


def test_ler_arquivo_existente(tmp_path):
    arquivo = tmp_path / "reuniao.txt"
    arquivo.write_text("Discussão sobre orçamento", encoding="utf-8")
    assert ler_arquivo(str(arquivo)) == "Discussão sobre orçamento"


def test_ler_arquivo_inexistente(tmp_path):
    with pytest.raises(EntradaInvalidaError):
        ler_arquivo(str(tmp_path / "nao_existe.txt"))


def test_ler_arquivo_com_codificacao_errada(tmp_path):
    arquivo = tmp_path / "latin.txt"
    arquivo.write_bytes("ação".encode("latin-1"))
    with pytest.raises(EntradaInvalidaError):
        ler_arquivo(str(arquivo))
