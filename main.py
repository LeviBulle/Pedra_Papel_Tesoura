import hashlib
import json
import random
import secrets
from pathlib import Path

import emoji
import pygame
from tkinter import *
from tkinter import messagebox, ttk

from visual_assets import VisualAssetLoader


# Paleta de cores usada na interface.
co0 = "#FFFFFF"
co1 = "#333333"
co2 = "#fcc058"
co3 = "#fff873"
co4 = "#34eb3d"
co5 = "#e85151"
co6 = "#f4f4f4"
fundo = "#3b3b3b"

# Configuracoes gerais da janela e do arquivo onde os usuarios sao salvos.
LARGURA_JANELA = 430
ALTURA_JANELA = 620
ARQUIVO_DADOS = Path(__file__).with_name("usuarios.json")

# Volumes base. O slider usa 50 como centro para manter o volume inicial agradavel.
VOLUME_MUSICA_PADRAO = 0.07
VOLUME_EFEITOS_PADRAO = 0.26
VOLUME_SLIDER_PADRAO = 50

# Tempos da apresentacao de cada round, em milissegundos.
INTERVALO_ROUND_MS = 1500
INTERVALOS_COUNTDOWN_MS = (619, 649, 639, 542)

# Regras de XP: vitorias dao pontos, derrotas tiram pontos.
XP_VITORIA_2_0 = 30
XP_VITORIA_2_1 = 20
XP_DERROTA_1_2 = -10
XP_DERROTA_0_2 = -20
XP_BASE_LEVEL = 100
MULTIPLICADOR_XP_LEVEL = 1.5

# Caminhos dos arquivos de musica e efeitos sonoros.
MUSICA_MENU = Path(__file__).with_name("assets") / "audio" / "menu_music.wav"
MUSICA_GAMEPLAY = Path(__file__).with_name("assets") / "audio" / "gameplay_music.wav"
MUSICA_LEADERBOARD = Path(__file__).with_name("assets") / "audio" / "leaderboard_music.wav"
SOM_CLICK = Path(__file__).with_name("assets") / "audio" / "click.wav"
SOM_COUNTDOWN = Path(__file__).with_name("assets") / "audio" / "countdown.wav"
SOM_ROUND_1 = Path(__file__).with_name("assets") / "audio" / "round_1.wav"
SOM_ROUND_2 = Path(__file__).with_name("assets") / "audio" / "round_2.wav"
SOM_ROUND_3 = Path(__file__).with_name("assets") / "audio" / "round_3.wav"
SOM_EMPATE = Path(__file__).with_name("assets") / "audio" / "empate.wav"
SOM_VITORIA = Path(__file__).with_name("assets") / "audio" / "voce_venceu.wav"
SOM_DERROTA = Path(__file__).with_name("assets") / "audio" / "voce_perdeu.wav"
SOM_GAME_WIN = Path(__file__).with_name("assets") / "audio" / "game-win.wav"
SOM_GAME_OVER = Path(__file__).with_name("assets") / "audio" / "game_over.wav"

# Opcoes jogaveis, simbolos exibidos nos botoes e regra de quem vence quem.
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
    """Controla toda a aplicacao: telas, audio, usuarios, partidas e ranking."""

    def __init__(self, janela):
        """Monta a janela principal e inicializa os dados do jogo.

        janela: objeto Tk que representa a janela raiz do tkinter.
        """
        self.janela = janela
        self.janela.title("Pedra, Papel e Tesoura")
        self.janela.geometry(f"{LARGURA_JANELA}x{ALTURA_JANELA}")
        self.janela.resizable(False, False)
        self.janela.configure(bg=co0)

        # Estado global do app: usuario logado, dados salvos e audio carregado.
        self.usuario_atual = None
        self.dados = self.carregar_dados()
        self.audio_disponivel = self.inicializar_audio()
        self.musica_atual = None
        self.volume_musica = VOLUME_MUSICA_PADRAO
        self.volume_efeitos = VOLUME_EFEITOS_PADRAO
        self.volume_musica_slider = VOLUME_SLIDER_PADRAO
        self.volume_efeitos_slider = VOLUME_SLIDER_PADRAO
        self.som_click = self.carregar_som(SOM_CLICK, "som de click")
        self.som_countdown = self.carregar_som(SOM_COUNTDOWN, "som da contagem")
        self.sons_round = {
            1: self.carregar_som(SOM_ROUND_1, "som do round 1"),
            2: self.carregar_som(SOM_ROUND_2, "som do round 2"),
            3: self.carregar_som(SOM_ROUND_3, "som do round 3"),
        }
        self.som_empate = self.carregar_som(SOM_EMPATE, "som de empate")
        self.som_vitoria = self.carregar_som(SOM_VITORIA, "som de vitoria")
        self.som_derrota = self.carregar_som(SOM_DERROTA, "som de derrota")
        self.som_game_win = self.carregar_som(SOM_GAME_WIN, "som de game win")
        self.som_game_over = self.carregar_som(SOM_GAME_OVER, "som de game over")
        self.assets_visuais = VisualAssetLoader()

        # Estilos compartilhados pelos botoes ttk.
        self.estilo = ttk.Style(self.janela)
        self.estilo.theme_use("clam")
        self.estilo.configure("TButton", font=("Arial", 10, "bold"), padding=8)
        self.estilo.configure("Menu.TButton", font=("Arial", 11, "bold"), padding=10)

        # A tela sempre usa um cabecalho fixo em cima e conteudo variavel embaixo.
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
        """Inicia o mixer do pygame e retorna True se o audio ficou disponivel."""
        try:
            pygame.mixer.init()
            return True
        except pygame.error as erro:
            messagebox.showwarning("Aviso", f"Nao foi possivel iniciar o audio:\n{erro}")
            return False

    def tocar_musica(self, caminho):
        """Toca uma musica em loop.

        caminho: Path do arquivo de musica que deve tocar.
        """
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
        """Carrega um efeito sonoro e aplica o volume atual.

        caminho: Path do arquivo .wav.
        descricao: texto usado em mensagens de aviso se o arquivo falhar.
        """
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
        """Toca o som de click.

        evento: objeto enviado pelo tkinter quando algum click acontece.
        """
        self.tocar_som(self.som_click)

    def tocar_som(self, som):
        """Toca um efeito sonoro se ele foi carregado corretamente.

        som: objeto pygame.mixer.Sound ou None.
        """
        if som:
            som.play()

    def ajustar_volume_musica(self, valor):
        """Atualiza o volume da musica de fundo.

        valor: numero vindo do slider, normalmente entre 0 e 100.
        """
        self.volume_musica_slider = float(valor)
        self.volume_musica = min(1, VOLUME_MUSICA_PADRAO * self.volume_musica_slider / VOLUME_SLIDER_PADRAO)
        if self.audio_disponivel:
            pygame.mixer.music.set_volume(self.volume_musica)

    def ajustar_volume_efeitos(self, valor):
        """Atualiza o volume de todos os efeitos sonoros.

        valor: numero vindo do slider, normalmente entre 0 e 100.
        """
        self.volume_efeitos_slider = float(valor)
        self.volume_efeitos = min(1, VOLUME_EFEITOS_PADRAO * self.volume_efeitos_slider / VOLUME_SLIDER_PADRAO)
        sons = (
            self.som_click,
            self.som_countdown,
            *self.sons_round.values(),
            self.som_empate,
            self.som_vitoria,
            self.som_derrota,
            self.som_game_win,
            self.som_game_over,
        )
        for som in sons:
            if som:
                som.set_volume(self.volume_efeitos)

    def parar_musica(self):
        """Para a musica de fundo que estiver tocando."""
        if self.audio_disponivel:
            pygame.mixer.music.stop()
            self.musica_atual = None

    def fechar_jogo(self):
        """Fecha o mixer de audio e encerra a janela do jogo."""
        self.parar_musica()
        if pygame.mixer.get_init():
            pygame.mixer.quit()
        self.janela.destroy()

    def carregar_dados(self):
        """Le usuarios.json e devolve a estrutura de dados dos usuarios."""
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
        """Completa campos que podem faltar em arquivos de usuarios antigos.

        dados: dicionario lido do arquivo usuarios.json.
        """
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
        """Salva um dicionario de dados recebido por parametro.

        dados: conteudo completo que sera gravado em usuarios.json.
        """
        with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, indent=4, ensure_ascii=False)

    def salvar_dados(self):
        """Salva self.dados no arquivo usuarios.json."""
        with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
            json.dump(self.dados, arquivo, indent=4, ensure_ascii=False)

    def xp_para_proximo_level(self, level):
        """Calcula quanto XP e necessario para sair de um level.

        level: level atual que sera usado no calculo.
        """
        return int(XP_BASE_LEVEL * (MULTIPLICADOR_XP_LEVEL ** (level - 1)))

    def progresso_level(self, xp_total):
        """Converte XP total em level, XP dentro do level e XP necessario.

        xp_total: experiencia acumulada do jogador.
        """
        level = 1
        xp_restante = max(0, xp_total)
        xp_necessario = self.xp_para_proximo_level(level)

        while xp_restante >= xp_necessario:
            xp_restante -= xp_necessario
            level += 1
            xp_necessario = self.xp_para_proximo_level(level)

        return level, xp_restante, xp_necessario

    def aplicar_xp(self, jogador, xp_ganho):
        """Aplica XP ao jogador sem deixar o total ficar negativo.

        jogador: dicionario do usuario dentro de self.dados.
        xp_ganho: quantidade positiva ou negativa de XP da partida.
        """
        jogador["xp"] = max(0, jogador.get("xp", 0) + xp_ganho)
        jogador["pontos"] = jogador["xp"]
        return jogador["xp"]

    def criar_hash_senha(self, senha, salt=None):
        """Cria o hash seguro da senha usando salt.

        senha: texto digitado pelo usuario.
        salt: texto aleatorio salvo junto do usuario; se vier None, cria um novo.
        """
        salt = salt or secrets.token_hex(16)
        senha_hash = hashlib.sha256(f"{salt}{senha}".encode("utf-8")).hexdigest()
        return salt, senha_hash

    def limpar_tela(self):
        """Remove todos os widgets do cabecalho e da area de conteudo."""
        for widget in self.frame_cima.winfo_children():
            widget.destroy()
        for widget in self.frame_baixo.winfo_children():
            widget.destroy()

    def cabecalho(self, titulo, subtitulo=""):
        """Desenha o cabecalho da tela atual.

        titulo: texto principal grande.
        subtitulo: texto menor abaixo do titulo.
        """
        self.frame_cima.configure(bg=co1)
        self.frame_baixo.configure(bg=co0)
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
        """Mostra o menu principal com os atalhos para cada tela."""
        self.tocar_musica(MUSICA_MENU)
        self.limpar_tela()
        nome = self.usuario_atual or "nenhum usuario conectado"
        self.cabecalho_menu_visual(nome)

        canvas = self.criar_canvas_menu()
        canvas.create_text(
            LARGURA_JANELA // 2 + 2,
            47,
            text="ESCOLHA SUA LUTA",
            fill="#050807",
            font=("Arial Black", 17),
        )
        canvas.create_text(
            LARGURA_JANELA // 2,
            45,
            text="ESCOLHA SUA LUTA",
            fill="#f0d9a6",
            font=("Arial Black", 17),
        )

        botoes = [
            ("JOGAR", self.mostrar_jogo),
            ("ENTRAR COM USUARIO", self.mostrar_login),
            ("CRIAR USUARIO", self.mostrar_cadastro),
            ("LEADERBOARD", self.mostrar_ranking),
            ("VOLUME", self.mostrar_volume),
            ("SAIR", self.fechar_jogo),
        ]

        for indice, (texto, comando) in enumerate(botoes):
            y = 105 + indice * 62
            self.desenhar_moldura_botao_menu(canvas, y)
            botao = Button(
                canvas,
                text=texto,
                command=comando,
                bg="#ead7ad",
                fg="#15100a",
                activebackground="#f27a10",
                activeforeground="#080604",
                bd=4,
                relief="raised",
                cursor="hand2",
                font=("Arial Black", 10),
            )
            canvas.create_window(LARGURA_JANELA // 2, y, window=botao, width=295, height=43)

    def cabecalho_menu_visual(self, nome):
        """Desenha o cabecalho visual exclusivo do menu principal.

        nome: usuario atual ou mensagem indicando que ninguem esta conectado.
        """
        self.frame_cima.configure(bg="#101918")
        self.frame_baixo.configure(bg="#071616")

        Label(
            self.frame_cima,
            text="PEDRA, PAPEL",
            bg="#101918",
            fg="#f0d9a6",
            font=("Arial Black", 20),
        ).pack(pady=(14, 0))
        Label(
            self.frame_cima,
            text="E TESOURA",
            bg="#101918",
            fg="#078477",
            font=("Arial Black", 18),
        ).pack()
        Label(
            self.frame_cima,
            text=f"Usuario atual: {nome}",
            bg="#101918",
            fg="#f27a10",
            font=("Arial", 9, "bold"),
        ).pack(pady=(2, 0))

    def criar_canvas_menu(self):
        """Cria o canvas visual do menu e aplica o fundo carregado via Pillow."""
        largura = LARGURA_JANELA
        altura = ALTURA_JANELA - 105
        canvas = Canvas(
            self.frame_baixo,
            width=largura,
            height=altura,
            bg="#071616",
            highlightthickness=0,
        )
        canvas.place(x=0, y=0, width=largura, height=altura)
        fundo_menu = self.assets_visuais.carregar_photoimage(
            "menu",
            "fundo_menu_principal.png",
            tamanho=(largura, altura),
        )
        canvas.create_image(0, 0, anchor=NW, image=fundo_menu)
        canvas.fundo_menu = fundo_menu
        return canvas

    def desenhar_moldura_botao_menu(self, canvas, y):
        """Desenha a borda grossa atras de cada botao real do menu.

        canvas: camada visual onde a moldura sera desenhada.
        y: posicao vertical central da moldura.
        """
        x1 = 52
        x2 = LARGURA_JANELA - 52
        y1 = y - 28
        y2 = y + 28
        canvas.create_rectangle(x1 + 4, y1 + 5, x2 + 4, y2 + 5, fill="#030807", outline="")
        canvas.create_rectangle(x1, y1, x2, y2, fill="#071615", outline="#f0d9a6", width=5)
        canvas.create_rectangle(x1 + 7, y1 + 7, x2 - 7, y2 - 7, outline="#078477", width=3)

    def mostrar_volume(self):
        """Mostra a tela de volume da musica e dos efeitos sonoros."""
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
        """Atualiza o volume da musica e o texto com a porcentagem.

        valor: valor recebido do slider.
        label: Label que exibe a porcentagem atual.
        """
        self.ajustar_volume_musica(valor)
        label.configure(text=f"{int(float(valor))}%")

    def atualizar_volume_efeitos(self, valor, label):
        """Atualiza o volume dos efeitos e o texto com a porcentagem.

        valor: valor recebido do slider.
        label: Label que exibe a porcentagem atual.
        """
        self.ajustar_volume_efeitos(valor)
        label.configure(text=f"{int(float(valor))}%")

    def mostrar_cadastro(self):
        """Mostra a tela de criacao de usuario."""
        self.limpar_tela()
        self.cabecalho("Criar usuario", "Digite um nome e uma senha para jogar")
        self.formulario_usuario("Cadastrar", self.cadastrar_usuario)

    def mostrar_login(self):
        """Mostra a tela de login."""
        self.limpar_tela()
        self.cabecalho("Entrar", "Acesse seu usuario para pontuar no ranking")
        self.formulario_usuario("Entrar", self.entrar_usuario)

    def formulario_usuario(self, texto_botao, acao):
        """Monta o formulario usado tanto para login quanto para cadastro.

        texto_botao: texto do botao principal, como Entrar ou Cadastrar.
        acao: funcao chamada ao enviar o formulario.
        """
        caixa = Frame(self.frame_baixo, bg=co0)
        caixa.pack(expand=True)

        Label(caixa, text="Nome de usuario", bg=co0, fg=co1, font=("Arial", 11)).pack(anchor=W)
        entrada_nome = ttk.Entry(caixa, width=32, font=("Arial", 11))
        entrada_nome.pack(pady=(4, 14))

        Label(caixa, text="Senha", bg=co0, fg=co1, font=("Arial", 11)).pack(anchor=W)
        entrada_senha = ttk.Entry(caixa, width=32, show="*", font=("Arial", 11))
        entrada_senha.pack(pady=(4, 18))

        def enviar_formulario(evento=None):
            """Envia o formulario pelo botao ou pela tecla Enter."""
            acao(entrada_nome.get(), entrada_senha.get())
            return "break"

        botao_acao = ttk.Button(
            caixa,
            text=texto_botao,
            command=enviar_formulario,
            width=22,
        )
        botao_acao.pack(pady=5)
        ttk.Button(caixa, text="Voltar ao menu", command=self.mostrar_menu, width=22).pack(pady=5)

        entrada_nome.bind("<Return>", enviar_formulario)
        entrada_senha.bind("<Return>", enviar_formulario)
        botao_acao.bind("<Return>", enviar_formulario)
        entrada_nome.focus()

    def cadastrar_usuario(self, nome, senha):
        """Valida e cria um usuario novo.

        nome: nome digitado no formulario.
        senha: senha digitada no formulario.
        """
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
        """Valida login e conecta o usuario atual.

        nome: nome digitado no formulario.
        senha: senha digitada no formulario.
        """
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
        """Monta a tela principal de jogo e inicia uma nova partida."""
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
        self.lbl_placar.pack(pady=(8, 2))

        self.barra_xp = ttk.Progressbar(self.frame_baixo, maximum=100, value=0, length=330)
        self.barra_xp.pack(pady=(0, 1))

        self.lbl_xp = Label(
            self.frame_baixo,
            text="",
            bg=co0,
            fg=co1,
            font=("Arial", 9),
        )
        self.lbl_xp.pack(pady=(0, 2))
        self.atualizar_barra_xp()

        self.lbl_contagem = Label(
            self.frame_baixo,
            text="",
            bg=co0,
            fg=co1,
            font=("Arial", 25, "bold"),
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
            height=6,
        )
        self.lbl_display.pack(pady=4)

        botoes = Frame(self.frame_baixo, bg=co0)
        botoes.pack(pady=6)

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
            height=1,
        )
        self.lbl_resultado.pack(pady=3)

        rodape = Frame(self.frame_baixo, bg=co0)
        rodape.pack(pady=(6, 0))
        self.btn_rodape_esq = ttk.Button(rodape, width=14)
        self.btn_rodape_esq.pack(side=LEFT, padx=5)
        self.btn_rodape_dir = ttk.Button(rodape, width=14)
        self.btn_rodape_dir.pack(side=LEFT, padx=5)
        self.preparar_nova_rodada()

    def iniciar_partida(self):
        """Reseta placar e contadores para uma partida nova."""
        self.round_atual = 1
        self.rounds_usuario = 0
        self.rounds_cpu = 0
        self.empates_partida = 0

    def texto_placar(self):
        """Gera o texto do placar mostrado no topo da tela de jogo."""
        placar = self.dados["usuarios"][self.usuario_atual]
        level, _, _ = self.progresso_level(placar.get("xp", 0))
        return (
            f"Round {self.round_atual}   "
            f"{self.usuario_atual}: {self.rounds_usuario} x {self.rounds_cpu} CPU   "
            f"Level {level}"
        )

    def atualizar_barra_xp(self):
        """Atualiza a barra visual de progresso de XP do jogador."""
        jogador = self.dados["usuarios"][self.usuario_atual]
        level, xp_level, xp_necessario = self.progresso_level(jogador.get("xp", 0))
        progresso = (xp_level / xp_necessario) * 100 if xp_necessario else 0
        self.barra_xp.configure(value=progresso)
        self.lbl_xp.configure(text=f"XP: {xp_level} / {xp_necessario} para o Level {level + 1}")

    def texto_display_inicial(self):
        """Gera o texto padrao do display antes da jogada ser escolhida."""
        return f"{self.usuario_atual}\n?\nx\n?\nCPU"

    def texto_display_resultado(self, usuario, cpu):
        """Gera o texto do display depois que usuario e CPU jogam.

        usuario: escolha feita pelo jogador.
        cpu: escolha aleatoria feita pelo computador.
        """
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
        """Recebe a jogada do usuario e finaliza o round.

        escolha_usuario: uma das opcoes em OPCOES.
        """
        self.configurar_rodape_aguarde()
        self.definir_botoes_jogada(DISABLED)

        self.escolha_usuario = escolha_usuario
        self.escolha_cpu = random.choice(OPCOES)
        self.lbl_resultado.configure(text="")
        self.lbl_display.configure(text="Preparando...")
        self.finalizar_rodada()

    def preparar_nova_rodada(self):
        """Prepara a interface, toca a chamada do round e libera os botoes depois."""
        self.lbl_placar.configure(text=self.texto_placar())
        self.lbl_display.configure(text=self.texto_display_inicial())
        self.lbl_resultado.configure(text="")
        self.configurar_rodape_aguarde()
        self.definir_botoes_jogada(DISABLED)
        self.animar_inicio_rodada([f"ROUND {self.round_atual}!", "JO", "KEN", "PO", "GO!"], 0)

    def definir_botoes_jogada(self, estado):
        """Ativa ou desativa todos os botoes de Pedra, Papel e Tesoura.

        estado: NORMAL para liberar ou DISABLED para bloquear.
        """
        for botao in self.botoes_jogada:
            botao.configure(state=estado)

    def configurar_rodape_menu(self):
        """Configura os botoes inferiores para navegar para Ranking ou Menu."""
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

    def configurar_rodape_aguarde(self):
        """Bloqueia os botoes inferiores durante animacoes e calculos."""
        self.btn_rodape_esq.configure(
            text="Aguarde",
            command=lambda: None,
            state=DISABLED,
        )
        self.btn_rodape_dir.configure(
            text="Aguarde",
            command=lambda: None,
            state=DISABLED,
        )

    def animar_inicio_rodada(self, mensagens, indice):
        """Mostra ROUND X e a sequencia JO KEN PO GO sincronizada com audio.

        mensagens: lista de textos que aparecem um por vez.
        indice: posicao atual dentro da lista de mensagens.
        """
        if indice < len(mensagens):
            self.lbl_contagem.configure(text=mensagens[indice])
            if indice == 0:
                self.tocar_som(self.sons_round.get(self.round_atual))
            if indice == 1:
                self.tocar_som(self.som_countdown)
            if indice == 0:
                intervalo = INTERVALO_ROUND_MS
            else:
                intervalo = INTERVALOS_COUNTDOWN_MS[indice - 1]
            self.janela.after(intervalo, lambda: self.animar_inicio_rodada(mensagens, indice + 1))
            return

        self.lbl_contagem.configure(text="Escolha sua jogada")
        self.lbl_display.configure(text=self.texto_display_inicial())
        self.lbl_resultado.configure(text="")
        self.configurar_rodape_menu()
        self.definir_botoes_jogada(NORMAL)

    def finalizar_rodada(self):
        """Compara as jogadas, atualiza placar, XP parcial e decide o proximo passo."""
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

        self.definir_botoes_jogada(DISABLED)

        if partida_encerrada:
            xp_ganho = self.finalizar_partida(jogador)
            self.salvar_dados()
            self.atualizar_barra_xp()
            self.configurar_rodape_aguarde()
            self.janela.after(1000, lambda: self.mostrar_finalizacao(xp_ganho))
        else:
            self.salvar_dados()
            self.configurar_rodape_aguarde()
            self.janela.after(1200, self.preparar_nova_rodada)

    def finalizar_partida(self, jogador):
        """Atualiza estatisticas finais da partida e calcula XP ganho ou perdido.

        jogador: dicionario do usuario atual dentro de self.dados.
        """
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
        """Mostra a tela final da partida.

        xp_ganho: quantidade de XP recebida ou perdida ao terminar a partida.
        """
        jogador_venceu = self.rounds_usuario == 2
        self.tocar_som(self.som_game_win if jogador_venceu else self.som_game_over)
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
        """Mostra o leaderboard ordenado por level, XP e desempenho."""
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
    # Este bloco so roda quando main.py e executado diretamente.
    janela = Tk()
    app = PedraPapelTesoura(janela)
    janela.mainloop()
