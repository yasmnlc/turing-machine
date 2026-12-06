import sys

from leitura import preparar
from maquina import MaquinaTuring


def ler_dados_execucao() -> tuple[str, list[str]]:
    if len(sys.argv) >= 2:
        caminho_regras = sys.argv[1]
        entradas = sys.argv[2:]
        return caminho_regras, entradas

    caminho_regras = input("Arquivo de regras (ex: exemplos/inversor.txt): ").strip()
    texto_entradas = input("Entradas separadas por espaço (ex: 0110): ").strip()
    entradas = texto_entradas.split() if texto_entradas else []
    return caminho_regras, entradas


def main() -> None:
    caminho_regras, entradas = ler_dados_execucao()

    try:
        instrucoes, estados, alfabeto, fita_inicial = preparar(caminho_regras, entradas)
    except (FileNotFoundError, ValueError) as erro:
        print(f"Erro: {erro}")
        return

    print(f"Estados: {sorted(estados)}")
    print(f"Alfabeto: {sorted(alfabeto)}")
    print(f"Fita inicial: {''.join(fita_inicial)}")
    print("=" * 50)

    maquina = MaquinaTuring(instrucoes=instrucoes, fita_inicial=fita_inicial)
    maquina.executar()


if __name__ == "__main__":
    main()
