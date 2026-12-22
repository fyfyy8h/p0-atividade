import json

import pytest

import main
from app.config import Config
from app.errors import CredencialAusenteError, ServicoIndisponivelError


@pytest.fixture(autouse=True)
def sem_arquivo_de_log(monkeypatch):
    monkeypatch.setattr(main, "configurar_logging", lambda: None)
    monkeypatch.setattr(main, "carregar_config", lambda: Config(api_key="chave-falsa"))


def _resposta_ok():
    corpo = json.dumps(
        {"palavras_chave": ["prazo do projeto", "orçamento"], "resumo": "Equipe discutiu prazo e orçamento."},
        ensure_ascii=False,
    )
    return {"candidates": [{"content": {"parts": [{"text": corpo}]}, "finishReason": "STOP"}]}


def test_fluxo_completo_com_arquivo(monkeypatch, tmp_path, capsys):
    arquivo = tmp_path / "reuniao.txt"
    arquivo.write_text("Discutimos o prazo do projeto e o orçamento.", encoding="utf-8")
    monkeypatch.setattr(main, "chamar_gemini", lambda payload, config: _resposta_ok())

    assert main.main(["--arquivo", str(arquivo)]) == 0
    saida = capsys.readouterr().out
    assert "prazo do projeto" in saida
    assert "Resumo:" in saida


def test_entrada_vazia_nao_chama_a_api(monkeypatch, tmp_path, capsys):
    arquivo = tmp_path / "vazio.txt"
    arquivo.write_text("   \n", encoding="utf-8")

    def nao_deve_chamar(payload, config):
        raise AssertionError("a API não deveria ser chamada com entrada vazia")

    monkeypatch.setattr(main, "chamar_gemini", nao_deve_chamar)
    assert main.main(["--arquivo", str(arquivo)]) == 1
    assert "vazio" in capsys.readouterr().err


def test_credencial_ausente_termina_de_forma_controlada(monkeypatch, capsys):
    def sem_chave():
        raise CredencialAusenteError("A chave da API não foi encontrada.")

    monkeypatch.setattr(main, "carregar_config", sem_chave)
    assert main.main([]) == 1
    assert "chave" in capsys.readouterr().err


def test_servico_indisponivel_mostra_mensagem_amigavel(monkeypatch, tmp_path, capsys):
    arquivo = tmp_path / "reuniao.txt"
    arquivo.write_text("texto qualquer", encoding="utf-8")

    def indisponivel(payload, config):
        raise ServicoIndisponivelError("O serviço do Gemini está indisponível no momento.")

    monkeypatch.setattr(main, "chamar_gemini", indisponivel)
    assert main.main(["--arquivo", str(arquivo)]) == 1
    erro = capsys.readouterr().err
    assert "indisponível" in erro
    assert "Traceback" not in erro
