import pytest
import requests

from src.dataset import BOSTON_URLS, COLUNAS, load_boston_data

LINHA = " ".join(["1.5"] * 14)


class Resposta:
    def __init__(self, texto):
        self.text = texto

    def raise_for_status(self):
        pass


def test_para_com_erro_claro_quando_o_download_falha(monkeypatch):
    def sem_rede(url, timeout):
        raise requests.exceptions.ConnectionError("sem rede")

    monkeypatch.setattr(requests, "get", sem_rede)
    with pytest.raises(RuntimeError, match="Não foi possível baixar o Boston Housing"):
        load_boston_data()


def test_usa_a_segunda_fonte_quando_a_primeira_nao_responde(monkeypatch):
    def so_a_segunda(url, timeout):
        if url == BOSTON_URLS[0]:
            raise requests.exceptions.ConnectTimeout("sem resposta")
        return Resposta('506,13,,\n"CRIM","ZN"\n' + "\n".join([LINHA.replace(" ", ",")] * 506))

    monkeypatch.setattr(requests, "get", so_a_segunda)
    df = load_boston_data()
    assert df.shape == (506, 14)
    assert list(df.columns) == COLUNAS


def test_recusa_arquivo_incompleto(monkeypatch):
    pagina = "Boston house-price data\n" + "\n".join([LINHA] * 505)
    monkeypatch.setattr(requests, "get", lambda url, timeout: Resposta(pagina))
    with pytest.raises(RuntimeError, match="vieram 7070 números, o esperado é 7084"):
        load_boston_data()
