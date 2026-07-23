import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from regras import TIPOLOGIA_KEYWORDS, classificar_tipologia, contar_matches


class TestTipologiaKeywords:
    """Testes para o dicionário TIPOLOGIA_KEYWORDS."""

    def test_dicionio_tem_6_classes(self):
        assert len(TIPOLOGIA_KEYWORDS) == 6

    def test_classes_corretas(self):
        expected_classes = {"DENUNCIA", "RECLAMACAO", "SUGESTAO", "ELOGIO", "SOLICITACAO", "INFORMACAO"}
        assert set(TIPOLOGIA_KEYWORDS.keys()) == expected_classes

    def test_cada_classe_tem_palavras_chave(self):
        for classe, palavras in TIPOLOGIA_KEYWORDS.items():
            assert len(palavras) > 0, f"Classe {classe} não tem palavras-chave"


class TestContarMatches:
    """Testes para a função contar_matches."""

    def test_conta_match_unico(self):
        texto = "Há um desvio de verba"
        assert contar_matches(texto, ["desvio"]) == 1

    def test_conta_multiplos_matches(self):
        texto = "corrupção e suborno foram descobertos"
        assert contar_matches(texto, ["corrupção", "suborno"]) == 2

    def test_conta_zero_matches(self):
        texto = "O tempo está bom hoje"
        assert contar_matches(texto, ["desvio", "corrupção"]) == 0

    def test_conta_case_insensitive(self):
        texto = "DESCOBRI UMA CORRUPÇÃO"
        assert contar_matches(texto, ["corrupção"]) == 1

    def test_conta_palavra_parcial_nao_conta(self):
        texto = "O desvio padrão é alto"
        assert contar_matches(texto, ["desvios"]) == 0


class TestClassificarTipologia:
    """Testes para a função classificar_tipologia."""

    def test_classifica_denuncia(self):
        texto = "Há um desvio de recursos e corrupção no projeto"
        assert classificar_tipologia(texto) == "DENUNCIA"

    def test_classifica_reclamacao(self):
        texto = "Há muita demora e falta de atendimento"
        assert classificar_tipologia(texto) == "RECLAMACAO"

    def test_classifica_sugestao(self):
        texto = "Eu sugiro que melhorem o sistema"
        assert classificar_tipologia(texto) == "SUGESTAO"

    def test_classifica_elogio(self):
        texto = "Parabéns pelo excelente trabalho"
        assert classificar_tipologia(texto) == "ELOGIO"

    def test_classifica_solicitacao(self):
        texto = "Eu solicito informações sobre o processo"
        assert classificar_tipologia(texto) == "SOLICITACAO"

    def test_classifica_informacao(self):
        texto = "Gostaria de saber como faço o cadastro"
        assert classificar_tipologia(texto) == "INFORMACAO"

    def test_classifica_nao_classificado(self):
        texto = "O céu está azul hoje"
        assert classificar_tipologia(texto) == "Nao Classificado"

    def test_empate_prioridade_denuncia(self):
        texto = "corrupção e demora"
        assert classificar_tipologia(texto) == "DENUNCIA"

    def test_empate_prioridade_reclamacao(self):
        texto = "demora e solicito"
        assert classificar_tipologia(texto) == "RECLAMACAO"

    def test_empate_prioridade_solicitacao(self):
        texto = "solicito e gostaria de saber"
        assert classificar_tipologia(texto) == "SOLICITACAO"

    def test_empate_prioridade_informacao(self):
        texto = "gostaria de saber e sugiro"
        assert classificar_tipologia(texto) == "INFORMACAO"

    def test_empate_prioridade_sugestao(self):
        texto = "sugiro e parabéns"
        assert classificar_tipologia(texto) == "SUGESTAO"

    def test_texto_vazio(self):
        assert classificar_tipologia("") == "Nao Classificado"

    def test_texto_none(self):
        assert classificar_tipologia(None) == "Nao Classificado"

    def test_classifica_case_insensitive(self):
        texto = "HÁ UM DESVIO DE RECURSOS"
        assert classificar_tipologia(texto) == "DENUNCIA"
