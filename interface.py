"""
interface.py - Interface gráfica (Tkinter) simples da Máquina de Turing quádrupla.

Usa leitura.preparar() para carregar regras e fita e executa
a máquina passo a passo, mostrando fita, cabeçote, estado e instrução.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from leitura import preparar, ESTADO_INICIAL, BRANCO

LARGURA_CELULA = 40
ALTURA_CELULA = 40


class InterfaceTuring:
    def __init__(self, root):
        self.root = root
        root.title("Máquina de Turing - instrução quádrupla")

        # Estado da máquina
        self.instrucoes = {}
        self.fita = []
        self.estado = ESTADO_INICIAL
        self.cabecote = 0
        self.passos = 0
        self.carregada = False
        self.terminou = False
        self.rodando = False

        self._montar_interface()

    # ------------------------------------------------------------------
    # Construção da tela
    # ------------------------------------------------------------------
    def _montar_interface(self):
        topo = ttk.Frame(self.root, padding=10)
        topo.pack(fill="x")

        ttk.Label(topo, text="Arquivo de regras:").grid(row=0, column=0, sticky="w")
        self.var_arquivo = tk.StringVar(value="exemplos/inversor.txt")
        ttk.Entry(topo, textvariable=self.var_arquivo, width=40).grid(
            row=0, column=1, padx=5, sticky="we"
        )
        ttk.Button(topo, text="Procurar...", command=self.escolher_arquivo).grid(
            row=0, column=2
        )

        ttk.Label(topo, text="Entradas (separadas por espaço):").grid(
            row=1, column=0, sticky="w", pady=(8, 0)
        )
        self.var_entradas = tk.StringVar(value="0110")
        ttk.Entry(topo, textvariable=self.var_entradas, width=40).grid(
            row=1, column=1, padx=5, pady=(8, 0), sticky="we"
        )
        ttk.Button(topo, text="Carregar", command=self.carregar).grid(
            row=1, column=2, pady=(8, 0)
        )
        topo.columnconfigure(1, weight=1)

        # Fita
        quadro_fita = ttk.LabelFrame(self.root, text="Fita", padding=5)
        quadro_fita.pack(fill="x", padx=10, pady=5)
        self.canvas = tk.Canvas(quadro_fita, height=ALTURA_CELULA + 50, bg="white")
        barra = ttk.Scrollbar(quadro_fita, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=barra.set)
        self.canvas.pack(fill="x")
        barra.pack(fill="x")

        # Informações
        info = ttk.Frame(self.root, padding=(10, 0))
        info.pack(fill="x")
        self.var_estado = tk.StringVar(value="Estado: -")
        self.var_cabecote = tk.StringVar(value="Cabeçote: -")
        self.var_passos = tk.StringVar(value="Passos: 0")
        self.var_instrucao = tk.StringVar(value="Instrução: -")
        ttk.Label(info, textvariable=self.var_estado, font=("TkDefaultFont", 11, "bold")).grid(row=0, column=0, sticky="w", padx=(0, 20))
        ttk.Label(info, textvariable=self.var_cabecote).grid(row=0, column=1, sticky="w", padx=(0, 20))
        ttk.Label(info, textvariable=self.var_passos).grid(row=0, column=2, sticky="w")
        ttk.Label(info, textvariable=self.var_instrucao).grid(row=1, column=0, columnspan=3, sticky="w", pady=(4, 0))

        # Botões
        botoes = ttk.Frame(self.root, padding=10)
        botoes.pack(fill="x")
        self.btn_passo = ttk.Button(botoes, text="Próximo passo", command=self.passo_manual)
        self.btn_passo.pack(side="left")
        self.btn_auto = ttk.Button(botoes, text="Executar tudo", command=self.alternar_auto)
        self.btn_auto.pack(side="left", padx=5)
        ttk.Button(botoes, text="Reiniciar", command=self.carregar).pack(side="left")

        ttk.Label(botoes, text="Intervalo (ms):").pack(side="left", padx=(20, 5))
        self.var_vel = tk.IntVar(value=400)
        ttk.Scale(botoes, from_=50, to=1000, variable=self.var_vel, orient="horizontal", length=150).pack(side="left")

        # Saída
        saida = ttk.Frame(self.root, padding=(10, 0))
        saida.pack(fill="x")
        ttk.Label(saida, text="Saída (fita):").pack(side="left")
        self.var_saida = tk.StringVar(value="-")
        ttk.Label(saida, textvariable=self.var_saida, font=("Courier", 12, "bold")).pack(side="left", padx=5)

        # Log
        quadro_log = ttk.LabelFrame(self.root, text="Histórico de passos", padding=5)
        quadro_log.pack(fill="both", expand=True, padx=10, pady=10)
        self.log = tk.Text(quadro_log, height=10, state="disabled", font=("Courier", 10))
        rolagem = ttk.Scrollbar(quadro_log, command=self.log.yview)
        self.log.configure(yscrollcommand=rolagem.set)
        self.log.pack(side="left", fill="both", expand=True)
        rolagem.pack(side="right", fill="y")

    # ------------------------------------------------------------------
    # Ações dos botões
    # ------------------------------------------------------------------
    def escolher_arquivo(self):
        caminho = filedialog.askopenfilename(
            title="Escolha o arquivo de regras",
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")],
        )
        if caminho:
            self.var_arquivo.set(caminho)

    def carregar(self):
        """Lê as regras e monta a fita (usa a função preparar)."""
        self.rodando = False
        self.btn_auto.configure(text="Executar tudo")
        entradas = self.var_entradas.get().split()
        try:
            self.instrucoes, _estados, _alfabeto, self.fita = preparar(
                self.var_arquivo.get(), entradas
            )
        except (ValueError, FileNotFoundError) as erro:
            self.carregada = False
            messagebox.showerror("Erro ao carregar", str(erro))
            return

        self.estado = ESTADO_INICIAL
        self.cabecote = 0
        self.passos = 0
        self.terminou = False
        self.carregada = True
        self._limpar_log()
        self._escrever_log("Máquina carregada. Fita inicial: " + "".join(self.fita))
        self.var_instrucao.set("Instrução: -")
        self._atualizar_tela()

    def passo_manual(self):
        if not self._pode_executar():
            return
        self.executar_passo()

    def alternar_auto(self):
        if not self._pode_executar():
            return
        self.rodando = not self.rodando
        self.btn_auto.configure(text="Pausar" if self.rodando else "Executar tudo")
        if self.rodando:
            self._loop_auto()

    def _loop_auto(self):
        if not self.rodando:
            return
        if not self.executar_passo():
            self.rodando = False
            self.btn_auto.configure(text="Executar tudo")
            return
        self.root.after(int(self.var_vel.get()), self._loop_auto)

    def _pode_executar(self):
        if not self.carregada:
            messagebox.showinfo("Aviso", "Clique em Carregar primeiro.")
            return False
        if self.terminou:
            messagebox.showinfo("Aviso", "A máquina já parou. Clique em Reiniciar.")
            return False
        return True

    # ------------------------------------------------------------------
    # Lógica da máquina (um passo)
    # Mesma regra do plano: L na posição 0 mantém o cabeçote e continua.
    # ------------------------------------------------------------------
    def executar_passo(self):
        simbolo = self.fita[self.cabecote]
        chave = (self.estado, simbolo)

        if chave not in self.instrucoes:
            self.terminou = True
            self._escrever_log(
                f"PARADA: não existe regra para ({self.estado}, {simbolo}). "
                f"Saída: {''.join(self.fita)}"
            )
            self.var_instrucao.set(f"Parou: sem regra para ({self.estado}, {simbolo})")
            self._atualizar_tela()
            return False

        acao, proximo = self.instrucoes[chave]
        texto = f"{self.estado} {simbolo} {acao} {proximo}"

        if acao == "R":
            self.cabecote += 1
            if self.cabecote >= len(self.fita):
                self.fita.append(BRANCO)  # fita infinita à direita
        elif acao == "L":
            if self.cabecote > 0:
                self.cabecote -= 1
            # na posição 0: mantém o cabeçote e continua
        else:
            self.fita[self.cabecote] = acao

        self.estado = proximo
        self.passos += 1
        self.var_instrucao.set(f"Instrução: {texto}")
        self._escrever_log(
            f"{self.passos:>3}. {texto:<16} cabeçote={self.cabecote}  fita={''.join(self.fita)}"
        )
        self._atualizar_tela()
        return True

    # ------------------------------------------------------------------
    # Desenho e log
    # ------------------------------------------------------------------
    def _atualizar_tela(self):
        self.var_estado.set(f"Estado: {self.estado}")
        self.var_cabecote.set(f"Cabeçote: {self.cabecote}")
        self.var_passos.set(f"Passos: {self.passos}")
        self.var_saida.set("".join(self.fita) if self.terminou else "(em execução)")
        self._desenhar_fita()

    def _desenhar_fita(self):
        self.canvas.delete("all")
        for i, simbolo in enumerate(self.fita):
            x0 = 5 + i * LARGURA_CELULA
            y0 = 10
            x1 = x0 + LARGURA_CELULA
            y1 = y0 + ALTURA_CELULA
            ativa = i == self.cabecote
            self.canvas.create_rectangle(
                x0, y0, x1, y1,
                fill="#ffe08a" if ativa else "#f2f2f2",
                outline="#333", width=3 if ativa else 1,
            )
            self.canvas.create_text(
                (x0 + x1) / 2, (y0 + y1) / 2,
                text=simbolo, font=("Courier", 16, "bold"),
            )
            self.canvas.create_text(
                (x0 + x1) / 2, y1 + 10, text=str(i), font=("TkDefaultFont", 8), fill="#666"
            )
            if ativa:
                self.canvas.create_text(
                    (x0 + x1) / 2, y1 + 28, text="^", font=("Courier", 14, "bold"), fill="#c00"
                )

        largura_total = 10 + len(self.fita) * LARGURA_CELULA
        self.canvas.configure(scrollregion=(0, 0, largura_total, ALTURA_CELULA + 50))
        # Mantém o cabeçote visível
        alvo = max(0, 5 + self.cabecote * LARGURA_CELULA - 200)
        self.canvas.xview_moveto(alvo / largura_total)

    def _escrever_log(self, texto):
        self.log.configure(state="normal")
        self.log.insert("end", texto + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _limpar_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")


def main():
    root = tk.Tk()
    root.geometry("760x540")
    InterfaceTuring(root)
    root.mainloop()


if __name__ == "__main__":
    main()