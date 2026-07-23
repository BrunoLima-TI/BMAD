import pytest
import sys
import os
import tempfile
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils import aplicar_vader, extrair_topicos, carregar_csv, anonimizar_texto


class TestAplicarVader:
    """Testes para a função aplicar_vader."""

    def test_texto_positivo(self):
        result = aplicar_vader("I love this amazing wonderful product!")
        assert result['sentimento'] == "POSITIVO"
        assert result['compound'] >= 0.05
        assert 1 <= result['intensidade'] <= 5

    def test_texto_negativo(self):
        result = aplicar_vader("This is terrible, I hate it, it's awful!")
        assert result['sentimento'] == "NEGATIVO"
        assert result['compound'] <= -0.05
        assert 1 <= result['intensidade'] <= 5

    def test_texto_neutro(self):
        result = aplicar_vader("O texto é sobre manifestações.")
        assert result['sentimento'] == "NEUTRO"
        assert -0.05 < result['compound'] < 0.05

    def test_texto_vazio(self):
        result = aplicar_vader("")
        assert result['sentimento'] == "NEUTRO"
        assert result['compound'] == 0.0

    def test_texto_none(self):
        result = aplicar_vader(None)
        assert result['sentimento'] == "NEUTRO"

    def test_intensidade_clamped(self):
        result = aplicar_vader("Eu adoro adoro amo amo adoro!")
        assert 1 <= result['intensidade'] <= 5

    def test_resultado_tem_todas_chaves(self):
        result = aplicar_vader("Teste")
        assert 'compound' in result
        assert 'sentimento' in result
        assert 'intensidade' in result


class TestExtrairTopicos:
    """Testes para a função extrair_topicos."""

    def test_lista_vazia(self):
        result = extrair_topicos([])
        assert result == []

    def test_topicos_basico(self):
        textos = [
            "Há falta de medicamento na saúde",
            "Falta de merenda na escola",
            "Falta de água na saúde",
            "Problema de transporte na saúde"
        ]
        result = extrair_topicos(textos, min_df=2)
        assert len(result) == 4
        for item in result:
            assert isinstance(item, str)

    def test_topicos_single_texto(self):
        textos = ["Há falta de medicamento"]
        result = extrair_topicos(textos, min_df=1)
        assert len(result) == 1

    def test_topicos_separa_por_ponto_virgula(self):
        textos = [
            "falta de medicamento e falta de água",
            "falta de medicamento e falta de água",
            "falta de medicamento e falta de água"
        ]
        result = extrair_topicos(textos, min_df=2)
        assert len(result) == 3
        # Verificar que o resultado tem formato de string
        assert all(isinstance(r, str) for r in result)

    def test_topicos_com_none(self):
        textos = ["texto válido", None, "outro texto"]
        result = extrair_topicos(textos, min_df=1)
        assert len(result) == 3


class TestCarregarCsv:
    """Testes para a função carregar_csv."""

    def test_carregar_csv_valido(self):
        # Criar CSV temporário
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8-sig') as f:
            f.write("id,texto,data\n")
            f.write("1,Teste de manifestação,2024-01-01\n")
            f.write("2,Outra manifestação,2024-01-02\n")
            f.flush()

            df = carregar_csv(f.name)
            assert len(df) == 2
            assert 'id' in df.columns
            assert 'texto' in df.columns

        os.unlink(f.name)

    def test_carregar_csv_colunas_faltando(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8-sig') as f:
            f.write("id,assunto\n")
            f.write("1,Teste\n")
            f.flush()

            with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
                carregar_csv(f.name)

        os.unlink(f.name)

    def test_carregar_csv_arquivo_nao_existe(self):
        with pytest.raises(FileNotFoundError):
            carregar_csv("arquivo_inexistente.csv")


class TestAnonimizarTexto:
    """Testes para a função anonimizar_texto."""

    def test_anonimizar_email(self):
        texto = "Contato: joao@email.com"
        result = anonimizar_texto(texto)
        assert "[EMAIL]" in result
        assert "joao@email.com" not in result

    def test_anonimizar_cpf(self):
        texto = "CPF: 12345678901"
        result = anonimizar_texto(texto)
        assert "[CPF]" in result
        assert "12345678901" not in result

    def test_anonimizar_telefone(self):
        texto = "Telefone: (71) 99999-8888"
        result = anonimizar_texto(texto)
        assert "[TELEFONE]" in result

    def test_anonimizar_texto_vazio(self):
        assert anonimizar_texto("") == ""

    def test_anonimizar_texto_none(self):
        assert anonimizar_texto(None) is None

    def test_anonimizar_preserva_conteudo(self):
        texto = "Manifestação sobre saúde pública"
        result = anonimizar_texto(texto)
        assert "saúde pública" in result
