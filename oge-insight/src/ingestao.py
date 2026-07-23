import sys
import os
import pandas as pd
from utils import carregar_csv


def validar_csv(df):
    """Valida que colunas obrigatórias existem."""
    colunas_obrigatorias = ['id', 'texto']
    colunas_faltando = [c for c in colunas_obrigatorias if c not in df.columns]
    if colunas_faltando:
        raise ValueError(f"Colunas obrigatórias ausentes: {colunas_faltando}")
    return True


def normalizar_df(df):
    """Normaliza o DataFrame: datas, strings."""
    if 'data' in df.columns:
        df['data'] = pd.to_datetime(df['data'], errors='coerce').dt.strftime('%Y-%m-%d')

    for col in df.select_dtypes(include=['object', 'str']).columns:
        df[col] = df[col].str.strip()

    return df


def main():
    if len(sys.argv) < 2:
        print("Uso: python src/ingestao.py <caminho_csv>")
        sys.exit(1)

    caminho_csv = sys.argv[1]

    try:
        df = carregar_csv(caminho_csv)
        df = normalizar_df(df)

        os.makedirs('data/raw', exist_ok=True)

        df.to_csv('data/raw/manifestacoes_normalizado.csv', index=False, encoding='utf-8-sig')
        print(f"Ingestão concluída. {len(df)} manifestações salvas em data/raw/manifestacoes_normalizado.csv")

    except ValueError as e:
        print(f"Erro de validação: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {caminho_csv}")
        sys.exit(1)


if __name__ == "__main__":
    main()
