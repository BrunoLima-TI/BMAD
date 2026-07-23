"""
Módulo de Regras Léxicas para classificação de tipologia de manifestações.

Este módulo é uma biblioteca pura sem dependências externas.
Contém dicionários de palavras-chave e funções de classificação.
"""

# Dicionário de palavras-chave para cada classe de tipologia
# Baseado na Cartilha da Ouvidoria (OGE-BA) e Lei 13.460/2017
TIPOLOGIA_KEYWORDS = {
    "DENUNCIA": [
        "desvio", "corrupção", "assédio", "fraude", "irregularidade",
        "suborno", "desvios", "desvios de recursos", "corrupção ativa",
        "corrupção passiva", "lavagem de dinheiro", "charlatanato"
    ],
    "RECLAMACAO": [
        "demora", "falta", "péssimo", "horrível", "descaso",
        "atraso", "problema", "insatisfação", "reclamação", "ruim",
        "lento", "inadequado", "defeito", "falha"
    ],
    "SUGESTAO": [
        "sugiro", "proponho", "que tal", "poderia", "sugestão",
        "proposta", "recomendo", "sugiro que", "proponho que"
    ],
    "ELOGIO": [
        "parabéns", "ótimo", "excelente", "agradeço", "bom trabalho",
        "maravilhoso", "excelente trabalho", "muito bom", "impressionante",
        "parabéns pela", "grato"
    ],
    "SOLICITACAO": [
        "solicito", "requeiro", "peço", "necessito", "preciso",
        "solicitação", "requerimento", "solicito que", "preciso de"
    ],
    "INFORMACAO": [
        "gostaria de saber", "informe", "quero saber", "como faço",
        "informação", "como posso", "onde encontro", "qual o procedimento"
    ]
}

# Ordem de prioridade para desempate (decrescente)
PRIORIDADE_CLASSES = [
    "DENUNCIA",
    "RECLAMACAO",
    "SOLICITACAO",
    "INFORMACAO",
    "SUGESTAO",
    "ELOGIO"
]


def contar_matches(texto: str, palavras_chave: list) -> int:
    """
    Conta quantas palavras-chave aparecem no texto.

    Args:
        texto: Texto da manifestação
        palavras_chave: Lista de palavras-chave para buscar

    Returns:
        Número de matches encontrados
    """
    if not texto or not isinstance(texto, str):
        return 0

    texto_lower = texto.lower()
    count = 0

    for palavra in palavras_chave:
        if palavra.lower() in texto_lower:
            count += 1

    return count


def classificar_tipologia(texto: str) -> str:
    """
    Classifica a tipologia de uma manifestação baseada em palavras-chave.

    Args:
        texto: Texto da manifestação a ser classificada

    Returns:
        Classe de tipologia (DENUNCIA, RECLAMACAO, SUGESTAO, ELOGIO,
        SOLICITACAO, INFORMACAO) ou "Nao Classificado" se nenhuma
        palavra-chave for encontrada.

    Regras:
        - Conta matches de palavras-chave para cada classe
        - Retorna a classe com mais matches
        - Em caso de empate, retorna a classe com maior prioridade
        - Se nenhuma palavra-chave for encontrada, retorna "Nao Classificado"
    """
    if not texto or not isinstance(texto, str):
        return "Nao Classificado"

    # Contar matches para cada classe
    contagens = {}
    for classe, palavras in TIPOLOGIA_KEYWORDS.items():
        contagens[classe] = contar_matches(texto, palavras)

    # Encontrar a classe com mais matches
    max_count = max(contagens.values())

    if max_count == 0:
        return "Nao Classificado"

    # Coletar classes com o máximo de matches (empate)
    classes_empatadas = [
        classe for classe, count in contagens.items()
        if count == max_count
    ]

    # Se houver empate, usar prioridade
    if len(classes_empatadas) > 1:
        for classe_prioridade in PRIORIDADE_CLASSES:
            if classe_prioridade in classes_empatadas:
                return classe_prioridade

    return classes_empatadas[0]
