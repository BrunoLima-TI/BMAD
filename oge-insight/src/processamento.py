import os
import time
import hashlib
from datetime import datetime
import pandas as pd
from utils import aplicar_vader, extrair_topicos, carregar_csv, anonimizar_texto
from regras import classificar_tipologia

VERSAO_MODELO = "v1.0.0"


def processar_manifestacao(row):
    """Processa uma única manifestação e retorna colunas enriquecidas."""
    texto_original = row.get('texto', '')
    texto_anonimizado = anonimizar_texto(texto_original)

    vader_result = aplicar_vader(texto_anonimizado)

    tipologia = classificar_tipologia(texto_anonimizado)

    if tipologia == "Nao Classificado" and 'tipologia_declarada' in row and pd.notna(row.get('tipologia_declarada')):
        tipologia = row['tipologia_declarada']

    return pd.Series({
        'texto_anonimizado': texto_anonimizado,
        'tipologia_sugerida': tipologia,
        'score_compound': vader_result['compound'],
        'sentimento': vader_result['sentimento'],
        'intensidade': vader_result['intensidade'],
        'topicos': ''
    })


def main():
    inicio = time.time()

    df = carregar_csv('data/raw/manifestacoes_normalizado.csv')

    resultados = df.apply(processar_manifestacao, axis=1)
    df = pd.concat([df, resultados], axis=1)

    textos_anonimizados = df['texto_anonimizado'].fillna('').tolist()
    topicos = extrair_topicos(textos_anonimizados, min_df=2)
    df['topicos'] = topicos

    df['versao_modelo'] = VERSAO_MODELO
    df['timestamp_processamento'] = datetime.now().isoformat()
    df['hash_texto'] = df['texto'].apply(lambda x: hashlib.sha256(str(x).encode()).hexdigest())

    os.makedirs('data/processed', exist_ok=True)
    df.to_csv('data/processed/manifestacoes_enriquecidas.csv', index=False, encoding='utf-8-sig')

    tempo = time.time() - inicio
    print(f"Processamento concluído. {len(df)} manifestações enriquecidas em {tempo:.1f}s.")


if __name__ == "__main__":
    main()
