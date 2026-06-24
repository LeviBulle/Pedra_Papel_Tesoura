import hashlib
import json
import random
import secrets
from pathlib import Path

import emoji
from tkinter import *
from tkinter import messagebox, ttk


# cores
co0 = "#FFFFFF"
co1 = "#333333"
co2 = "#fcc058"
co3 = "#fff873"
co4 = "#34eb3d"
co5 = "#e85151"
co6 = "#f4f4f4"
fundo = "#3b3b3b"

LARGURA_JANELA = 430
ALTURA_JANELA = 620
ARQUIVO_DADOS = Path(__file__).with_name("usuarios.json")
OPCOES = ("Pedra", "Papel", "Tesoura")
SIMBOLOS = {
    "Pedra": emoji.emojize(":raised_fist:"),
    "Papel": emoji.emojize(":raised_hand:"),
    "Tesoura": emoji.emojize(":victory_hand:").replace("\ufe0f", ""),
}
VENCE_DE = {
    "Pedra": "Tesoura",
    "Papel": "Pedra",
    "Tesoura": "Papel",
}


class PedraPapelTesoura:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Pedra, Papel e Tesoura")
        self.janela.geometry(f"{LARGURA_JANELA}x{ALTURA_JANELA}")
        self.janela.resizable(False, False)
        self.janela.configure(bg=co0)

        self.usuario_atual = None
        self.dados = self.carregar_dados()

        self.estilo = ttk.Style(self.janela)
        self.estilo.theme_use("clam")
        self.estilo.configure("TButton", font=("Arial", 10, "bold"), padding=8)
        self.estilo.configure("Menu.TButton", font=("Arial", 11, "bold"), padding=10)

        self.frame_cima = Frame(janela, width=LARGURA_JANELA, height=105, bg=co1, relief="raised")
        self.frame_cima.place(x=0, y=0, width=LARGURA_JANELA, height=105)
        self.frame_cima.pack_propagate(False)

        self.frame_baixo = Frame(
            janela,
            width=LARGURA_JANELA,
            height=ALTURA_JANELA - 105,
            bg=co0,
            relief="flat",
        )
        self.frame_baixo.place(x=0, y=105, width=LARGURA_JANELA, height=ALTURA_JANELA - 105)
        self.frame_baixo.pack_propagate(False)

        self.mostrar_menu()

    def carregar_dados(self):
        if not ARQUIVO_DADOS.exists():
            return {"usuarios": {}}

        try:
            with ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
                if "usuarios" not in dados:
                    return {"usuarios": {}}
                return dados
        except (json.JSONDecodeError, OSError):
            messagebox.showwarning(
                "Aviso",
                "Nao foi possivel ler usuarios.json. Um novo arquivo sera criado.",
            )
            return {"usuarios": {}}

    def salvar_dados(self):
        with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
            json.dump(self.dados, arquivo, indent=4, ensure_ascii=False)

    def criar_hash_senha(self, senha, salt=None):
        salt = salt or secrets.token_hex(16)
        senha_hash = hashlib.sha256(f"{salt}{senha}".encode("utf-8")).hexdigest()
        return salt, senha_hash

    def limpar_tela(self):
        for widget in self.frame_cima.winfo_children():
            widget.destroy()
        for widget in self.frame_baixo.winfo_children():
            widget.destroy()

    def cabecalho(self, titulo, subtitulo=""):
        Label(
            self.frame_cima,
            text=titulo,
            bg=co1,
            fg=co2,
            font=("Arial", 22, "bold"),
        ).pack(pady=(18, 3))

        Label(
            self.frame_cima,
            text=subtitulo,
            bg=co1,
            fg=co0,
            font=("Arial", 10),
        ).pack()

    def mostrar_menu(self):
        self.limpar_tela()
        nome = self.usuario_atual or "nenhum usuario conectado"
        self.cabecalho("Pedra, Papel e Tesoura", f"Usuario atual: {nome}")

        caixa = Frame(self.frame_baixo, bg=co0)
        caixa.pack(expand=True)

        botoes = [
            ("Jogar", self.mostrar_jogo),
            ("Entrar com usuario", self.mostrar_login),
            ("Criar usuario", self.mostrar_cadastro),
            ("Leaderboard", self.mostrar_ranking),
            ("Sair", self.janela.destroy),
        ]

        for texto, comando in botoes:
            ttk.Button(
                caixa,
                text=texto,
                command=comando,
                style="Menu.TButton",
                width=24,
            ).pack(pady=7)

    def mostrar_cadastro(self):
        self.limpar_tela()
        self.cabecalho("Criar usuario", "Digite um nome e uma senha para jogar")
        self.formulario_usuario("Cadastrar", self.cadastrar_usuario)

    def mostrar_login(self):
        self.limpar_tela()
        self.cabecalho("Entrar", "Acesse seu usuario para pontuar no ranking")
        self.formulario_usuario("Entrar", self.entrar_usuario)

    def formulario_usuario(self, texto_botao, acao):
        caixa = Frame(self.frame_baixo, bg=co0)
        caixa.pack(expand=True)

        Label(caixa, text="Nome de usuario", bg=co0, fg=co1, font=("Arial", 11)).pack(anchor=W)
        entrada_nome = ttk.Entry(caixa, width=32, font=("Arial", 11))
        entrada_nome.pack(pady=(4, 14))

        Label(caixa, text="Senha", bg=co0, fg=co1, font=("Arial", 11)).pack(anchor=W)
        entrada_senha = ttk.Entry(caixa, width=32, show="*", font=("Arial", 11))
        entrada_senha.pack(pady=(4, 18))

        ttk.Button(
            caixa,
            text=texto_botao,
            command=lambda: acao(entrada_nome.get(), entrada_senha.get()),
            width=22,
        ).pack(pady=5)
        ttk.Button(caixa, text="Voltar ao menu", command=self.mostrar_menu, width=22).pack(pady=5)

        entrada_nome.focus()

    def cadastrar_usuario(self, nome, senha):
        nome = nome.strip()
        if len(nome) < 3:
            messagebox.showerror("Erro", "O nome precisa ter pelo menos 3 caracteres.")
            return
        if len(senha) < 4:
            messagebox.showerror("Erro", "A senha precisa ter pelo menos 4 caracteres.")
            return
        if nome in self.dados["usuarios"]:
            messagebox.showerror("Erro", "Esse usuario ja existe.")
            return

        salt, senha_hash = self.criar_hash_senha(senha)
        self.dados["usuarios"][nome] = {
            "salt": salt,
            "senha_hash": senha_hash,
            "vitorias": 0,
            "empates": 0,
            "derrotas": 0,
            "pontos": 0,
            "partidas": 0,
        }
        self.salvar_dados()
        self.usuario_atual = nome
        messagebox.showinfo("Pronto", f"Usuario {nome} criado e conectado.")
        self.mostrar_menu()

    def entrar_usuario(self, nome, senha):
        nome = nome.strip()
        usuario = self.dados["usuarios"].get(nome)
        if not usuario:
            messagebox.showerror("Erro", "Usuario nao encontrado.")
            return

        _, senha_hash = self.criar_hash_senha(senha, usuario["salt"])
        if senha_hash != usuario["senha_hash"]:
            messagebox.showerror("Erro", "Senha incorreta.")
            return

        self.usuario_atual = nome
        messagebox.showinfo("Bem-vindo", f"Usuario {nome} conectado.")
        self.mostrar_menu()

    def mostrar_jogo(self):
        if not self.usuario_atual:
            messagebox.showwarning("Login necessario", "Entre com um usuario antes de jogar.")
            self.mostrar_login()
            return

        self.limpar_tela()
        self.cabecalho("Jo Ken Po!", f"Boa sorte, {self.usuario_atual}")

        self.lbl_placar = Label(
            self.frame_baixo,
            text=self.texto_placar(),
            bg=co0,
            fg=co1,
            font=("Arial", 10, "bold"),
        )
        self.lbl_placar.pack(pady=(16, 8))

        self.lbl_contagem = Label(
            self.frame_baixo,
            text="Escolha sua jogada",
            bg=co0,
            fg=co1,
            font=("Arial", 24, "bold"),
            width=18,
            height=2,
        )
        self.lbl_contagem.pack()

        self.lbl_display = Label(
            self.frame_baixo,
            text=self.texto_display_inicial(),
            bg=co6,
            fg=co1,
            font=("Arial", 12, "bold"),
            justify=CENTER,
            relief="groove",
            width=35,
            height=7,
        )
        self.lbl_display.pack(pady=6)

        botoes = Frame(self.frame_baixo, bg=co0)
        botoes.pack(pady=8)

        self.botoes_jogada = []
        for opcao in OPCOES:
            botao = Button(
                botoes,
                text=f"{SIMBOLOS[opcao]}\n{opcao}",
                bg=co2,
                fg=co1,
                activebackground=co3,
                relief="raised",
                font=("Arial", 12, "bold"),
                width=10,
                height=3,
                command=lambda escolha=opcao: self.iniciar_rodada(escolha),
            )
            botao.pack(side=LEFT, padx=7)
            self.botoes_jogada.append(botao)

        self.lbl_resultado = Label(
            self.frame_baixo,
            text="",
            bg=co0,
            fg=co1,
            font=("Arial", 14, "bold"),
            height=2,
        )
        self.lbl_resultado.pack(pady=5)

        rodape = Frame(self.frame_baixo, bg=co0)
        rodape.pack(pady=(14, 8))
        self.btn_rodape_esq = ttk.Button(rodape, width=14)
        self.btn_rodape_esq.pack(side=LEFT, padx=5)
        self.btn_rodape_dir = ttk.Button(rodape, width=14)
        self.btn_rodape_dir.pack(side=LEFT, padx=5)
        self.configurar_rodape_menu()

    def texto_placar(self):
        placar = self.dados["usuarios"][self.usuario_atual]
        return (
            f"Pontos: {placar['pontos']}   "
            f"Vitorias: {placar['vitorias']}   "
            f"Empates: {placar['empates']}   "
            f"Derrotas: {placar['derrotas']}"
        )

    def texto_display_inicial(self):
        return f"{self.usuario_atual}\n?\nx\n?\nCPU"

    def texto_display_resultado(self, usuario, cpu):
        return (
            f"{self.usuario_atual}\n"
            f"{usuario}\n"
            f"{SIMBOLOS[usuario]}\n"
            f"x\n"
            f"{SIMBOLOS[cpu]}\n"
            f"{cpu}\n"
            "CPU"
        )

    def iniciar_rodada(self, escolha_usuario):
        self.btn_rodape_esq.configure(state=DISABLED)
        self.btn_rodape_dir.configure(state=DISABLED)
        for botao in self.botoes_jogada:
            botao.configure(state=DISABLED)

        self.escolha_usuario = escolha_usuario
        self.escolha_cpu = random.choice(OPCOES)
        self.lbl_resultado.configure(text="")
        self.lbl_display.configure(text="Preparando...")
        self.animar_contagem(["Jo", "Ken", "PO!"], 0)

    def preparar_nova_rodada(self):
        self.lbl_contagem.configure(text="Escolha sua jogada")
        self.lbl_display.configure(text=self.texto_display_inicial())
        self.lbl_resultado.configure(text="")
        self.configurar_rodape_menu()

        for botao in self.botoes_jogada:
            botao.configure(state=NORMAL)

    def configurar_rodape_menu(self):
        self.btn_rodape_esq.configure(
            text="Ranking",
            command=self.mostrar_ranking,
            state=NORMAL,
        )
        self.btn_rodape_dir.configure(
            text="Menu",
            command=self.mostrar_menu,
            state=NORMAL,
        )

    def configurar_rodape_resultado(self):
        self.btn_rodape_esq.configure(
            text="Continuar",
            command=self.preparar_nova_rodada,
            state=NORMAL,
        )
        self.btn_rodape_dir.configure(
            text="Parar",
            command=self.mostrar_menu,
            state=NORMAL,
        )

    def animar_contagem(self, palavras, indice):
        if indice < len(palavras):
            self.lbl_contagem.configure(text=palavras[indice])
            self.janela.after(700, lambda: self.animar_contagem(palavras, indice + 1))
            return

        self.finalizar_rodada()

    def finalizar_rodada(self):
        usuario = self.escolha_usuario
        cpu = self.escolha_cpu
        jogador = self.dados["usuarios"][self.usuario_atual]

        if usuario == cpu:
            texto = "Empate!"
            cor = co2
            jogador["empates"] += 1
            jogador["pontos"] += 1
        elif VENCE_DE[usuario] == cpu:
            texto = "Voce venceu!"
            cor = co4
            jogador["vitorias"] += 1
            jogador["pontos"] += 3
        else:
            texto = "CPU venceu!"
            cor = co5
            jogador["derrotas"] += 1

        jogador["partidas"] += 1
        self.salvar_dados()

        self.lbl_placar.configure(text=self.texto_placar())
        self.lbl_contagem.configure(text="Resultado")
        self.lbl_display.configure(text=self.texto_display_resultado(usuario, cpu))
        self.lbl_resultado.configure(text=texto, fg=cor)

        for botao in self.botoes_jogada:
            botao.configure(state=DISABLED)

        self.configurar_rodape_resultado()

    def mostrar_ranking(self):
        self.limpar_tela()
        self.cabecalho("Leaderboard", "Ranking salvo por usuario")

        colunas = ("posicao", "usuario", "pontos", "vitorias", "empates", "derrotas", "partidas")
        tabela = ttk.Treeview(self.frame_baixo, columns=colunas, show="headings", height=12)

        titulos = {
            "posicao": "#",
            "usuario": "Usuario",
            "pontos": "Pontos",
            "vitorias": "V",
            "empates": "E",
            "derrotas": "D",
            "partidas": "Partidas",
        }
        larguras = {
            "posicao": 40,
            "usuario": 110,
            "pontos": 60,
            "vitorias": 45,
            "empates": 45,
            "derrotas": 45,
            "partidas": 65,
        }

        for coluna in colunas:
            tabela.heading(coluna, text=titulos[coluna])
            tabela.column(coluna, width=larguras[coluna], anchor=CENTER)

        ranking = sorted(
            self.dados["usuarios"].items(),
            key=lambda item: (
                item[1].get("pontos", 0),
                item[1].get("vitorias", 0),
                -item[1].get("derrotas", 0),
            ),
            reverse=True,
        )

        for posicao, (nome, info) in enumerate(ranking, start=1):
            tabela.insert(
                "",
                END,
                values=(
                    posicao,
                    nome,
                    info.get("pontos", 0),
                    info.get("vitorias", 0),
                    info.get("empates", 0),
                    info.get("derrotas", 0),
                    info.get("partidas", 0),
                ),
            )

        tabela.pack(pady=(18, 12), padx=12)

        botoes = Frame(self.frame_baixo, bg=co0)
        botoes.pack()
        ttk.Button(botoes, text="Jogar", command=self.mostrar_jogo, width=14).pack(side=LEFT, padx=5)
        ttk.Button(botoes, text="Menu", command=self.mostrar_menu, width=14).pack(side=LEFT, padx=5)


if __name__ == "__main__":
    janela = Tk()
    app = PedraPapelTesoura(janela)
    janela.mainloop()
