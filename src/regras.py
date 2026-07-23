TIPOLOGIA_KEYWORDS = {
    "DENUNCIA": [
        "desvio", "corrupção", "assédio", "fraude", "irregularidade",
        "suborno", "desvios", "desvios de verba",
        "má gestão", "desvio de recursos", "corrupção ativa",
        "corrupção passiva", "propina", "extorsão", "peculato",
        "abuso de poder", "crime de responsabilidade", "denunciar"
    ],
    "RECLAMACAO": [
        "demora", "falta", "péssimo", "horrível", "descaso",
        "atraso", "problema", "nunca", "sempre", "nunca resolve",
        "não atende", "não funciona", "lento", "incompetente",
        "pior serviço", "nunca responde", "ignoram",
        "reclamação", "reclamar"
    ],
    "SUGESTAO": [
        "sugiro", "proponho", "que tal", "poderia", "sugestão",
        "proposta", "sugerir", "propor", "ideal", "recomendo",
        "melhoria", "melhorar", "deveria", "gostaria de sugerir"
    ],
    "ELOGIO": [
        "parabéns", "ótimo", "excelente", "agradeço", "bom trabalho",
        "maravilhoso", "incrível", "fantástico", "muito bom",
        "excelente trabalho", "muito obrigado", "obrigado",
        "obrigada", "excelente atendimento"
    ],
    "SOLICITACAO": [
        "solicito", "requeiro", "peço", "necessito", "solicitação",
        "preciso", "gostaria de", "solicitar", "requerer",
        "necessito de", "preciso de", "solicito gentilmente",
        "peço gentilmente", "requeio"
    ],
    "INFORMACAO": [
        "gostaria de saber", "informe", "quero saber", "como faço",
        "informação", "saber", "consultar", "consulta",
        "como posso", "onde posso", "qual o", "quanto custa",
        "horário", "endereço", "telefone", "site"
    ]
}

PRIORIDADE_EMPATE = [
    "DENUNCIA",
    "RECLAMACAO",
    "SOLICITACAO",
    "INFORMACAO",
    "SUGESTAO",
    "ELOGIO"
]


def contar_matches(texto, palavras_chave):
    texto_lower = texto.lower()
    count = 0
    for palavra in palavras_chave:
        if palavra.lower() in texto_lower:
            count += 1
    return count


def classificar_tipologia(texto):
    if not isinstance(texto, str) or not texto.strip():
        return "Nao Classificado"

    texto_lower = texto.lower()
    scores = {}

    for classe, keywords in TIPOLOGIA_KEYWORDS.items():
        scores[classe] = contar_matches(texto_lower, keywords)

    max_score = max(scores.values())

    if max_score == 0:
        return "Nao Classificado"

    vencedoras = [c for c, s in scores.items() if s == max_score]

    if len(vencedoras) == 1:
        return vencedoras[0]

    for classe in PRIORIDADE_EMPATE:
        if classe in vencedoras:
            return classe

    return vencedoras[0]
