from typing import Any

from leitura import BRANCO, ESTADO_INICIAL

Instrucoes = dict[tuple[str, str], tuple[str, str]]
RegistroPasso = dict[str, Any]


class MaquinaTuring:
    def __init__(
        self,
        instrucoes: Instrucoes,
        fita_inicial: list[str],
        estado_inicial: str = ESTADO_INICIAL,
    ) -> None:
        self.instrucoes: Instrucoes = instrucoes
        self.fita: list[str] = list(fita_inicial)
        if not self.fita:
            self.fita.append(BRANCO)
        self.estado_atual: str = estado_inicial
        self.posicao_cabecote: int = 0
        self.passos_executados: int = 0
        self.finalizada: bool = False

    def executar_passo(self) -> RegistroPasso | None:
        if self.finalizada:
            return None

        simbolo_lido = self.fita[self.posicao_cabecote]
        chave_transicao = (self.estado_atual, simbolo_lido)

        if chave_transicao not in self.instrucoes:
            self.finalizada = True
            return None

        acao, proximo_estado = self.instrucoes[chave_transicao]
        estado_anterior = self.estado_atual

        if acao == "R":
            self.posicao_cabecote += 1
            if self.posicao_cabecote >= len(self.fita):
                self.fita.append(BRANCO)
        elif acao == "L":
            if self.posicao_cabecote == 0:
                self.fita.insert(0, BRANCO)
            else:
                self.posicao_cabecote -= 1
        else:
            self.fita[self.posicao_cabecote] = acao

        self.estado_atual = proximo_estado
        self.passos_executados += 1

        return {
            "passo": self.passos_executados,
            "instrucao": f"{estado_anterior} {simbolo_lido} {acao} {proximo_estado}",
            "posicao_cabecote": self.posicao_cabecote,
            "fita": list(self.fita),
        }

    def formatar_fita(self) -> tuple[str, str]:
        linha_fita = " ".join(self.fita)
        marcadores: list[str] = []
        for indice, simbolo in enumerate(self.fita):
            largura = len(simbolo)
            if indice == self.posicao_cabecote:
                marcadores.append("^".center(largura))
            else:
                marcadores.append(" " * largura)
        linha_cabecote = " ".join(marcadores)
        return linha_fita, linha_cabecote

    def exibir_passo(self, registro: RegistroPasso) -> None:
        linha_fita, linha_cabecote = self.formatar_fita()
        prefixo = "Fita: "
        espacos = " " * len(prefixo)

        print(f"Passo {registro['passo']} | Instrução: {registro['instrucao']}")
        print(f"Cabeçote: {registro['posicao_cabecote']}")
        print(f"{prefixo}{linha_fita}")
        print(f"{espacos}{linha_cabecote}")
        print("-" * 50)

    def executar(self, limite_passos: int = 10000) -> list[str]:
        linha_inicial, cabecote_inicial = self.formatar_fita()
        print(f"Estado inicial: {self.estado_atual} | Cabeçote: {self.posicao_cabecote}")
        print(f"Fita: {linha_inicial}")
        print(f"      {cabecote_inicial}")
        print("-" * 50)

        limite_atingido = False

        while not self.finalizada:
            if self.passos_executados >= limite_passos:
                limite_atingido = True
                break

            registro = self.executar_passo()
            if registro is not None:
                self.exibir_passo(registro)

        if limite_atingido:
            print(f"Execução interrompida: limite de {limite_passos} passos atingido.")
        else:
            print("Execução finalizada.")

        print(f"Fita final: {''.join(self.fita)}")
        print(f"Total de passos: {self.passos_executados}")
        return list(self.fita)
