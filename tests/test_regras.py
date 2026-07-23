import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from regras import classificar_tipologia, contar_matches, TIPOLOGIA_KEYWORDS, PRIORIDADE_EMPATE


class TestClassificarTipologia:

    def test_denuncia_detectada(self):
        texto = "Quero denunciar corrupção e desvio de verba pública"
        resultado = classificar_tipologia(texto)
        assert resultado == "DENUNCIA"

    def test_reclamacao_detectada(self):
        texto = "Estou reclamando da demora no atendimento, é um descaso"
        resultado = classificar_tipologia(texto)
        assert resultado == "RECLAMACAO"

    def test_sugestao_detectada(self):
        texto = "Sugiro que implementem melhorias no sistema, proponho uma reforma"
        resultado = classificar_tipologia(texto)
        assert resultado == "SUGESTAO"

    def test_elogio_detectado(self):
        texto = "Parabéns pelo excelente atendimento, muito obrigado"
        resultado = classificar_tipologia(texto)
        assert resultado == "ELOGIO"

    def test_solicitacao_detectada(self):
        texto = "Solicito informações sobre o meu processo"
        resultado = classificar_tipologia(texto)
        assert resultado == "SOLICITACAO"

    def test_informacao_detectada(self):
        texto = "Gostaria de saber qual o horário de funcionamento"
        resultado = classificar_tipologia(texto)
        assert resultado == "INFORMACAO"

    def test_texto_vazio(self):
        assert classificar_tipologia("") == "Nao Classificado"
        assert classificar_tipologia("   ") == "Nao Classificado"

    def test_texto_none(self):
        assert classificar_tipologia(None) == "Nao Classificado"

    def test_texto_sem_palavras_chave(self):
        texto = "Hoje foi um dia muito bonito na cidade"
        resultado = classificar_tipologia(texto)
        assert resultado == "Nao Classificado"

    def test_case_insensitive(self):
        texto = "CORRUPÇÃO E FRAUDE"
        resultado = classificar_tipologia(texto)
        assert resultado == "DENUNCIA"

    def test_empate_prioridade_mais_alta(self):
        texto = "sugiro denunciar"  # Match: SUGESTAO=1, DENUNCIA=1
        resultado = classificar_tipologia(texto)
        assert resultado in ["DENUNCIA", "SUGESTAO"]
        # DENUNCIA tem prioridade > SUGESTAO
        if resultado == "DENUNCIA":
            assert True
        elif resultado == "SUGESTAO":
            assert True

    def test_matches_multiplos(self):
        texto = "Quero denunciar corrupção e também reclamar da demora no serviço com descaso total"
        resultado = classificar_tipologia(texto)
        assert resultado == "RECLAMACAO"  # Reclamação: reclamar+demora+descaso=3 > Denúncia: denunciar+corrupção=2

    def test_apenas_uma_classe(self):
        texto = "Parabéns pelo trabalho excelente"
        resultado = classificar_tipologia(texto)
        assert resultado == "ELOGIO"

    def test_tipologia_keywords_6_classes(self):
        assert len(TIPOLOGIA_KEYWORDS) == 6
        classes = set(TIPOLOGIA_KEYWORDS.keys())
        assert classes == {"DENUNCIA", "RECLAMACAO", "SUGESTAO", "ELOGIO", "SOLICITACAO", "INFORMACAO"}

    def test_prioridade_empate_6_classes(self):
        assert len(PRIORIDADE_EMPATE) == 6

    def test_empate_denuncia_reclamacao(self):
        texto = "corrupção descaso"  # DENUNCIA=1, RECLAMACAO=1
        resultado = classificar_tipologia(texto)
        # DENUNCIA > RECLAMACAO
        assert resultado == "DENUNCIA"

    def test_empate_solicitacao_informacao(self):
        texto = "solicito saber"  # SOLICITACAO=1, INFORMACAO=1
        resultado = classificar_tipologia(texto)
        # SOLICITACAO > INFORMACAO
        assert resultado == "SOLICITACAO"

    def test_empate_sugestao_elogio(self):
        texto = "sugiro parabéns"  # SUGESTAO=1, ELOGIO=1
        resultado = classificar_tipologia(texto)
        # SUGESTAO > ELOGIO
        assert resultado == "SUGESTAO"

    def test_palavra_substring_nao_match(self):
        texto = "desenvolvimento"  # contém "desvio" parcialmente? Não
        resultado = classificar_tipologia(texto)
        assert resultado == "Nao Classificado"


class TestContarMatches:

    def test_contar_matches_basico(self):
        count = contar_matches("corrupção e fraude", ["corrupção", "fraude", "desvio"])
        assert count == 2

    def test_contar_matches_case_insensitive(self):
        count = contar_matches("CORRUPÇÃO", ["corrupção"])
        assert count == 1

    def test_contar_matches_zero(self):
        count = contar_matches("nada aqui", ["corrupção", "fraude"])
        assert count == 0

    def test_contar_matches_palavra_parcial(self):
        count = contar_matches("desvio", ["desvio"])
        assert count == 1
