import pytest
import sys
import os
import tempfile
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from ingestao import validar_csv, normalizar_df


class TestValidarCsv:
    """Testes para a função validar_csv."""

    def test_valida_csv_valido(self):
        df = pd.DataFrame({'id': [1, 2], 'texto': ['a', 'b']})
        assert validar_csv(df) is True

    def test_valida_csv_com_colunas_extras(self):
        df = pd.DataFrame({'id': [1], 'texto': ['a'], 'data': ['2024-01-01'], 'orgao': ['saude']})
        assert validar_csv(df) is True

    def test_valida_csv_falta_id(self):
        df = pd.DataFrame({'texto': ['a']})
        with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
            validar_csv(df)

    def test_valida_csv_falta_texto(self):
        df = pd.DataFrame({'id': [1]})
        with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
            validar_csv(df)

    def test_valida_csv_falta_todas(self):
        df = pd.DataFrame({'nome': ['a']})
        with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
            validar_csv(df)


class TestNormalizarDf:
    """Testes para a função normalizar_df."""

    def test_normaliza_datas(self):
        df = pd.DataFrame({'id': [1], 'texto': ['a'], 'data': ['01/01/2024']})
        result = normalizar_df(df)
        assert result['data'].iloc[0] == '2024-01-01'

    def test_normaliza_strings_trim(self):
        df = pd.DataFrame({'id': [1], 'texto': ['  texto com espaços  ']})
        result = normalizar_df(df)
        assert result['texto'].iloc[0] == 'texto com espaços'

    def test_normaliza_sem_coluna_data(self):
        df = pd.DataFrame({'id': [1], 'texto': ['a']})
        result = normalizar_df(df)
        assert len(result) == 1

    def test_normaliza_data_invalida(self):
        df = pd.DataFrame({'id': [1], 'texto': ['a'], 'data': ['data_invalida']})
        result = normalizar_df(df)
        assert pd.isna(result['data'].iloc[0])
