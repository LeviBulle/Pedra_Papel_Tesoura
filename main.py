import hashlib
import json
import random
import secrets
from pathlib import Path

import emoji
import pygame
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
VOLUME_MUSICA_PADRAO = 0.07
VOLUME_EFEITOS_PADRAO = 0.26
VOLUME_SLIDER_PADRAO = 50
XP_VITORIA_2_0 = 30
XP_VITORIA_2_1 = 20
XP_DERROTA_1_2 = -10
XP_DERROTA_0_2 = -20
XP_BASE_LEVEL = 100
MULTIPLICADOR_XP_LEVEL = 1.5
MUSICA_MENU = Path(__file__).with_name("assets") / "audio" / "menu_music.wav"
MUSICA_GAMEPLAY = Path(__file__).with_name("assets") / "audio" / "gameplay_music.wav"
MUSICA_LEADERBOARD = Path(__file__).with_name("assets") / "audio" / "leaderboard_music.wav"
SOM_CLICK = Path(__file__).with_name("assets") / "audio" / "click.wav"
SOM_EMPATE = Path(__file__).with_name("assets") / "audio" / "empate.wav"
SOM_VITORIA = Path(__file__).with_name("assets") / "audio" / "voce_venceu.wav"
SOM_DERROTA = Path(__file__).with_name("assets") / "audio" / "voce_perdeu.wav"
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
        self.audio_disponivel = self.inicializar_audio()
        self.musica_atual = None
        self.volume_musica = VOLUME_MUSICA_PADRAO
        self.volume_efeitos = VOLUME_EFEITOS_PADRAO
        self.volume_musica_slider = VOLUME_SLIDER_PADRAO
        self.volume_efeitos_slider = VOLUME_SLIDER_PADRAO
        self.som_click = self.carregar_som(SOM_CLICK, "som de click")
        self.som_empate = self.carregar_som(SOM_EMPATE, "som de empate")
        self.som_vitoria = self.carregar_som(SOM_VITORIA, "som de vitoria")
        self.som_derrota = self.carregar_som(SOM_DERROTA, "som de derrota")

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

        self.janela.protocol("WM_DELETE_WINDOW", self.fechar_jogo)
        self.janela.bind_all("<Button-1>", self.tocar_click)
        self.mostrar_menu()

    def inicializar_audio(self):
        try:
            pygame.mixer.init()
            return True
        except pygame.error as erro:
            messagebox.showwarning("Aviso", f"Nao foi possivel iniciar o audio:\n{erro}")
            return False

    def tocar_musica(self, caminho):
        if not self.audio_disponivel:
            return

        if not caminho.exists():
            messagebox.showwarning("Aviso", f"Musica nao encontrada em:\n{caminho}")
            return

        if self.musica_atual == caminho and pygame.mixer.music.get_busy():
            return

        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(str(caminho))
            pygame.mixer.music.set_volume(self.volume_musica)
            pygame.mixer.music.play(-1)
            self.musica_atual = caminho
        except pygame.error as erro:
            messagebox.showwarning("Aviso", f"Nao foi possivel tocar a musica:\n{erro}")

    def carregar_som(self, caminho, descricao):
        if not self.audio_disponivel:
            return None

        if not caminho.exists():
            messagebox.showwarning("Aviso", f"{descricao.capitalize()} nao encontrado em:\n{caminho}")
            return None

        try:
            som = pygame.mixer.Sound(str(caminho))
            som.set_volume(self.volume_efeitos)
            return som
        except pygame.error as erro:
            messagebox.showwarning("Aviso", f"Nao foi possivel carregar {descricao}:\n{erro}")
            return None

    def tocar_click(self, evento=None):
        self.tocar_som(self.som_click)

    def tocar_som(self, som):
        if som:
            som.play()

    def ajustar_volume_musica(self, valor):
        self.volume_musica_slider = float(valor)
        self.volume_musica = min(1, VOLUME_MUSICA_PADRAO * self.volume_musica_slider / VOLUME_SLIDER_PADRAO)
        if self.audio_disponivel:
            pygame.mixer.music.set_volume(self.volume_musica)

    def ajustar_volume_efeitos(self, valor):
        self.volume_efeitos_slider = float(valor)
        self.volume_efeitos = min(1, VOLUME_EFEITOS_PADRAO * self.volume_efeitos_slider / VOLUME_SLIDER_PADRAO)
        for som in (self.som_click, self.som_empate, self.som_vitoria, self.som_derrota):
            if som:
                som.set_volume(self.volume_efeitos)

    def parar_musica(self):
        if self.audio_disponivel:
            pygame.mixer.music.stop()
            self.musica_atual = None

    def fechar_jogo(self):
        self.parar_musica()
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        self.janela.destroy()

    def carregar_dados(self):
        if not ARQUIVO_DADOS.exists():
            return {"usuarios": {}}

        try:
            with ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
                if "usuarios" not in dados:
                    return {"usuarios": {}}
                self.atualizar_usuarios_antigos(dados)
                return dados
        except (json.JSONDecodeError, OSError):
            messagebox.showwarning(
                "Aviso",
                "Nao foi possivel ler usuarios.json. Um novo arquivo sera criado.",
            )
            return {"usuarios": {}}

    def atualizar_usuarios_antigos(self, dados):
        alterou = False
        for usuario in dados.get("usuarios", {}).values():
            if "xp" not in usuario:
                usuario["xp"] = max(0, usuario.get("pontos", 0))
                alterou = True
            for campo in ("vitorias", "empates", "derrotas", "pontos", "partidas"):
                if campo not in usuario:
                    usuario[campo] = 0
                    alterou = True
        if alterou:
            self.salvar_dados_externos(dados)

    def salvar_dados_externos(self, dados):
        with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, indent=4, ensure_ascii=False)

    def salvar_dados(self):
        with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
            json.dump(self.dados, arquivo, indent=4, ensure_ascii=False)

    def xp_para_proximo_level(self, level):
        return int(XP_BASE_LEVEL * (MULTIPLICADOR_XP_LEVEL ** (level - 1)))

    def progresso_level(self, xp_total):
        level = 1
        xp_restante = max(0, xp_total)
        xp_necessario = self.xp_para_proximo_level(level)

        while xp_restante >= xp_necessario:
            xp_restante -= xp_necessario
            level += 1
            xp_necessario = self.xp_para_proximo_level(level)

        return level, xp_restante, xp_necessario

    def aplicar_xp(self, jogador, xp_ganho):
        jogador["xp"] = max(0, jogador.get("xp", 0) + xp_ganho)
        jogador["pontos"] = jogador["xp"]
        return jogador["xp"]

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
        self.tocar_musica(MUSICA_MENU)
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
            ("Volume", self.mostrar_volume),
            ("Sair", self.fechar_jogo),
        ]

        for texto, comando in botoes:
            ttk.Button(
                caixa,
                text=texto,
                command=comando,
                style="Menu.TButton",
                width=24,
            ).pack(pady=7)

    def mostrar_volume(self):
        self.tocar_musica(MUSICA_MENU)
        self.limpar_tela()
        self.cabecalho("Volume", "Ajuste musica e efeitos sonoros")

        caixa = Frame(self.frame_baixo, bg=co0)
        caixa.pack(expand=True, fill=X, padx=42)

        Label(
            caixa,
            text="Musica",
            bg=co0,
            fg=co1,
            font=("Arial", 12, "bold"),
        ).pack(anchor=W, pady=(8, 2))

        lbl_musica = Label(
            caixa,
            text=f"{int(self.volume_musica_slider)}%",
            bg=co0,
            fg=co1,
            font=("Arial", 10),
        )
        lbl_musica.pack(anchor=E)

        escala_musica = ttk.Scale(
            caixa,
            from_=0,
            to=100,
            orient=HORIZONTAL,
            command=lambda valor: self.atualizar_volume_musica(valor, lbl_musica),
        )
        escala_musica.set(self.volume_musica_slider)
        escala_musica.pack(fill=X, pady=(0, 22))

        Label(
            caixa,
            text="Efeitos sonoros",
            bg=co0,
            fg=co1,
            font=("Arial", 12, "bold"),
        ).pack(anchor=W, pady=(8, 2))

        lbl_efeitos = Label(
            caixa,
            text=f"{int(self.volume_efeitos_slider)}%",
            bg=co0,
            fg=co1,
            font=("Arial", 10),
        )
        lbl_efeitos.pack(anchor=E)

        escala_efeitos = ttk.Scale(
            caixa,
            from_=0,
            to=100,
            orient=HORIZONTAL,
            command=lambda valor: self.atualizar_volume_efeitos(valor, lbl_efeitos),
        )
        escala_efeitos.set(self.volume_efeitos_slider)
        escala_efeitos.pack(fill=X, pady=(0, 28))

        botoes = Frame(caixa, bg=co0)
        botoes.pack()
        ttk.Button(botoes, text="Testar efeito", command=lambda: self.tocar_som(self.som_click), width=14).pack(
            side=LEFT,
            padx=5,
        )
        ttk.Button(botoes, text="Voltar", command=self.mostrar_menu, width=14).pack(side=LEFT, padx=5)

    def atualizar_volume_musica(self, valor, label):
        self.ajustar_volume_musica(valor)
        label.configure(text=f"{int(float(valor))}%")

    def atualizar_volume_efeitos(self, valor, label):
        self.ajustar_volume_efeitos(valor)
        label.configure(text=f"{int(float(valor))}%")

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
            "xp": 0,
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

        self.tocar_musica(MUSICA_GAMEPLAY)
        self.iniciar_partida()
        self.limpar_tela()
        self.cabecalho("Jo Ken Po!", f"Boa sorte, {self.usuario_atual}")

        self.lbl_placar = Label(
            self.frame_baixo,
            text=self.texto_placar(),
            bg=co0,
            fg=co1,
            font=("Arial", 10, "bold"),
        )
        self.lbl_placar.pack(pady=(10, 4))

        self.barra_xp = ttk.Progressbar(self.frame_baixo, maximum=100, value=0, length=330)
        self.barra_xp.pack(pady=(0, 2))

        self.lbl_xp = Label(
            self.frame_baixo,
            text="",
            bg=co0,
            fg=co1,
            font=("Arial", 9),
        )
        self.lbl_xp.pack(pady=(0, 4))
        self.atualizar_barra_xp()

        self.lbl_contagem = Label(
            self.frame_baixo,
            text="Escolha sua jogada",
            bg=co0,
            fg=co1,
            font=("Arial", 20, "bold"),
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

    def iniciar_partida(self):
        self.round_atual = 1
        self.rounds_usuario = 0
        self.rounds_cpu = 0
        self.empates_partida = 0

    def texto_placar(self):
        placar = self.dados["usuarios"][self.usuario_atual]
        level, _, _ = self.progresso_level(placar.get("xp", 0))
        return (
            f"Round {self.round_atual}   "
            f"{self.usuario_atual}: {self.rounds_usuario} x {self.rounds_cpu} CPU   "
            f"Level {level}"
        )

    def atualizar_barra_xp(self):
        jogador = self.dados["usuarios"][self.usuario_atual]
        level, xp_level, xp_necessario = self.progresso_level(jogador.get("xp", 0))
        progresso = (xp_level / xp_necessario) * 100 if xp_necessario else 0
        self.barra_xp.configure(value=progresso)
        self.lbl_xp.configure(text=f"XP: {xp_level} / {xp_necessario} para o Level {level + 1}")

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
        self.lbl_placar.configure(text=self.texto_placar())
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
        partida_encerrada = False

        if usuario == cpu:
            texto = "Empate!"
            cor = co2
            som_resultado = self.som_empate
            self.empates_partida += 1
            jogador["empates"] += 1
        elif VENCE_DE[usuario] == cpu:
            self.rounds_usuario += 1
            texto = "Round vencido!"
            cor = co4
            som_resultado = self.som_vitoria
            partida_encerrada = self.rounds_usuario == 2
        else:
            self.rounds_cpu += 1
            texto = "Round perdido!"
            cor = co5
            som_resultado = self.som_derrota
            partida_encerrada = self.rounds_cpu == 2

        self.tocar_som(som_resultado)

        if usuario != cpu and not partida_encerrada:
            self.round_atual += 1

        self.lbl_placar.configure(text=self.texto_placar())
        self.lbl_contagem.configure(text="Resultado")
        self.lbl_display.configure(text=self.texto_display_resultado(usuario, cpu))
        self.lbl_resultado.configure(text=texto, fg=cor)

        for botao in self.botoes_jogada:
            botao.configure(state=DISABLED)

        if partida_encerrada:
            xp_ganho = self.finalizar_partida(jogador)
            self.salvar_dados()
            self.atualizar_barra_xp()
            self.btn_rodape_esq.configure(text="Aguarde", command=lambda: None, state=DISABLED)
            self.btn_rodape_dir.configure(text="Aguarde", command=lambda: None, state=DISABLED)
            self.janela.after(1000, lambda: self.mostrar_finalizacao(xp_ganho))
        else:
            self.salvar_dados()
            self.configurar_rodape_resultado()

    def finalizar_partida(self, jogador):
        jogador["partidas"] += 1

        if self.rounds_usuario == 2:
            jogador["vitorias"] += 1
            xp_ganho = XP_VITORIA_2_0 if self.rounds_cpu == 0 else XP_VITORIA_2_1
        else:
            jogador["derrotas"] += 1
            xp_ganho = XP_DERROTA_0_2 if self.rounds_usuario == 0 else XP_DERROTA_1_2

        self.aplicar_xp(jogador, xp_ganho)
        return xp_ganho

    def mostrar_finalizacao(self, xp_ganho):
        jogador_venceu = self.rounds_usuario == 2
        self.limpar_tela()
        self.cabecalho("finalize ele!", f"{self.usuario_atual}: {self.rounds_usuario} x {self.rounds_cpu} CPU")

        caixa = Frame(self.frame_baixo, bg=co0)
        caixa.pack(expand=True)

        mensagem = "jogador venceu!" if jogador_venceu else "jogador perdeu!"
        cor = co4 if jogador_venceu else co5
        Label(
            caixa,
            text=mensagem,
            bg=co0,
            fg=cor,
            font=("Arial", 24, "bold"),
        ).pack(pady=(0, 16))

        texto_xp = f"XP: +{xp_ganho}" if xp_ganho >= 0 else f"XP: {xp_ganho}"
        Label(
            caixa,
            text=texto_xp,
            bg=co0,
            fg=co1,
            font=("Arial", 14, "bold"),
        ).pack(pady=(0, 10))

        jogador = self.dados["usuarios"][self.usuario_atual]
        level, xp_level, xp_necessario = self.progresso_level(jogador.get("xp", 0))
        Label(
            caixa,
            text=f"Level {level}   XP {xp_level}/{xp_necessario}",
            bg=co0,
            fg=co1,
            font=("Arial", 11),
        ).pack(pady=(0, 20))

        botoes = Frame(caixa, bg=co0)
        botoes.pack()
        ttk.Button(botoes, text="Jogar de novo", command=self.mostrar_jogo, width=14).pack(side=LEFT, padx=5)
        ttk.Button(botoes, text="Menu", command=self.mostrar_menu, width=14).pack(side=LEFT, padx=5)

    def mostrar_ranking(self):
        self.tocar_musica(MUSICA_LEADERBOARD)
        self.limpar_tela()
        self.cabecalho("Leaderboard", "Ranking por level e experiencia")

        colunas = ("posicao", "usuario", "level", "xp", "progresso", "vitorias", "derrotas", "partidas")
        tabela = ttk.Treeview(self.frame_baixo, columns=colunas, show="headings", height=12)

        titulos = {
            "posicao": "#",
            "usuario": "Usuario",
            "level": "Lvl",
            "xp": "XP",
            "progresso": "Prox.",
            "vitorias": "V",
            "derrotas": "D",
            "partidas": "P",
        }
        larguras = {
            "posicao": 30,
            "usuario": 85,
            "level": 45,
            "xp": 55,
            "progresso": 70,
            "vitorias": 35,
            "derrotas": 35,
            "partidas": 45,
        }

        for coluna in colunas:
            tabela.heading(coluna, text=titulos[coluna])
            tabela.column(coluna, width=larguras[coluna], anchor=CENTER)

        ranking = sorted(
            self.dados["usuarios"].items(),
            key=lambda item: (
                self.progresso_level(item[1].get("xp", 0))[0],
                item[1].get("xp", 0),
                item[1].get("vitorias", 0),
                -item[1].get("derrotas", 0),
            ),
            reverse=True,
        )

        for posicao, (nome, info) in enumerate(ranking, start=1):
            level, xp_level, xp_necessario = self.progresso_level(info.get("xp", 0))
            tabela.insert(
                "",
                END,
                values=(
                    posicao,
                    nome,
                    level,
                    info.get("xp", 0),
                    f"{xp_level}/{xp_necessario}",
                    info.get("vitorias", 0),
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
