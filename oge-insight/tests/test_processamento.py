import pytest
import sys
import os
import tempfile
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from processamento import processar_manifestacao, VERSAO_MODELO


class TestProcessarManifestacao:
    """Testes para a função processar_manifestacao."""

    def test_processa_manifestacao_basica(self):
        row = pd.Series({'id': 1, 'texto': 'Há falta de medicamento no hospital'})
        result = processar_manifestacao(row)
        assert 'texto_anonimizado' in result
        assert 'tipologia_sugerida' in result
        assert 'score_compound' in result
        assert 'sentimento' in result
        assert 'intensidade' in result
        assert 'topicos' in result

    def test_processa_manifestacao_anonimiza(self):
        row = pd.Series({'id': 1, 'texto': 'Contato: joao@email.com - falta de medicamento'})
        result = processar_manifestacao(row)
        assert '[EMAIL]' in result['texto_anonimizado']
        assert 'joao@email.com' not in result['texto_anonimizado']

    def test_processa_manifestacao_fallback_tipologia(self):
        row = pd.Series({
            'id': 1,
            'texto': 'Manifestação sem palavras-chave',
            'tipologia_declarada': 'DENUNCIA'
        })
        result = processar_manifestacao(row)
        assert result['tipologia_sugerida'] == 'DENUNCIA'

    def test_processa_manifestacao_sem_fallback(self):
        row = pd.Series({'id': 1, 'texto': 'Manifestação sem palavras-chave'})
        result = processar_manifestacao(row)
        assert result['tipologia_sugerida'] == 'Nao Classificado'

    def test_versao_modelo(self):
        assert VERSAO_MODELO == "v1.0.0"

    def test_processa_manifestacao_texto_vazio(self):
        row = pd.Series({'id': 1, 'texto': ''})
        result = processar_manifestacao(row)
        assert result['sentimento'] == 'NEUTRO'
        assert result['score_compound'] == 0.0
