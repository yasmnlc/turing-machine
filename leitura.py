"""Transforma o arquivo de regras e as strings de entrada nas estruturas que o motor de execuçãp (maquina.py)) vai usar."""

BRANCO = "B"
ESTADO_INICIAL = "q0"
MOVIMENTOS = ("R", "L")

def carregar_instrucoes(caminho):
    """
    Lê o arquivo de quádruplas e devolve um dicionário:
        (qi, sj) -> (acao, ql)
    'acao' pode ser 'R', 'L' ou um símbolo a ser escrito (sk).
    Linhas em branco e comentários (#) são ignorados.
    """
    instrucoes = {}

    try:
        arquivo = open(caminho, encoding="utf-8")
    except FileNotFoundError:
        raise FileNotFoundError(f"Arquivo de regras não encontrado: {caminho}")

    with arquivo:
        for numero, linha in enumerate(arquivo, start=1):
            linha = linha.split("#")[0].strip()  # remove comentário e espaços
            if not linha:
                continue

            partes = linha.split()
            if len(partes) != 4:
                raise ValueError(
                    f"Linha {numero}: esperado 4 elementos (qi sj acao ql), "
                    f"mas encontrei {len(partes)}: '{linha}'"
                )

            qi, sj, acao, ql = partes

            if len(sj) != 1:
                raise ValueError(
                    f"Linha {numero}: o símbolo lido '{sj}' deve ter 1 caractere"
                )
            if acao not in MOVIMENTOS and len(acao) != 1:
                raise ValueError(
                    f"Linha {numero}: a ação '{acao}' deve ser R, L "
                    f"ou um símbolo de 1 caractere"
                )
            if (qi, sj) in instrucoes:
                raise ValueError(
                    f"Linha {numero}: já existe regra para ({qi}, {sj}). "
                    f"A máquina deve ser determinística"
                )

            instrucoes[(qi, sj)] = (acao, ql)

    if not instrucoes:
        raise ValueError("O arquivo de regras não contém nenhuma instrução")

    return instrucoes

def extrair_conjuntos(instrucoes):
    """
    Percorre as instruções e devolve:
      - estados: todos os qi e ql
      - alfabeto: todos os sj e sk (sem contar R e L, que são movimentos)
    """
    estados = set()
    alfabeto = set()

    for (qi, sj), (acao, ql) in instrucoes.items():
        estados.add(qi)
        estados.add(ql)
        alfabeto.add(sj)
        if acao not in MOVIMENTOS:
            alfabeto.add(acao)

    return estados, alfabeto

def montar_fita(entradas):
    """
    Recebe uma lista de strings (ex.: ["abc", "def"]) e devolve a fita inicial
    como lista de caracteres, começando com B e separando as entradas por B.
        ["abc", "def"] -> ['B','a','b','c','B','d','e','f']
    """
    fita = [BRANCO]
    for i, palavra in enumerate(entradas):
        if i > 0:
            fita.append(BRANCO)
        fita.extend(palavra)
    return fita


def preparar(caminho_regras, entradas):

    instrucoes = carregar_instrucoes(caminho_regras)
    estados, alfabeto = extrair_conjuntos(instrucoes)

    if ESTADO_INICIAL not in estados:
        raise ValueError(
            f"O estado inicial '{ESTADO_INICIAL}' não aparece em nenhuma instrução"
        )

    fita = montar_fita(entradas)
    return instrucoes, estados, alfabeto, fita