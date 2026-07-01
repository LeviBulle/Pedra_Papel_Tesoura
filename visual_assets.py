from pathlib import Path

from PIL import Image, ImageTk


CORTE_RODAPE_FUNDO = 90


class VisualAssetLoader:
    """Carrega imagens visuais usando caminhos relativos ao projeto."""

    def __init__(self, base_dir=None):
        """Define a pasta base do projeto.

        base_dir: pasta raiz do projeto. Se vier None, usa a pasta deste arquivo.
        """
        self.base_dir = Path(base_dir or Path(__file__).resolve().parent)
        self.assets_dir = self.base_dir / "assets" / "visuais"
        self.fundos_dir = self.base_dir / "assets" / "fundos"
        self._cache = {}

    def caminho(self, *partes):
        """Monta um caminho dentro de assets/visuais.

        partes: pedacos do caminho, por exemplo ("menu", "fundo.png").
        """
        return self.assets_dir.joinpath(*partes)

    def carregar_imagem(self, *partes, tamanho=None):
        """Abre uma imagem PIL e redimensiona se necessario.

        partes: pedacos do caminho dentro de assets/visuais.
        tamanho: tupla (largura, altura) ou None para manter o tamanho original.
        """
        caminho = self.caminho(*partes)
        imagem = Image.open(str(caminho)).convert("RGBA")
        if tamanho:
            imagem = imagem.resize(tamanho, Image.LANCZOS)
        return imagem

    def carregar_photoimage(self, *partes, tamanho=None):
        """Carrega uma imagem pronta para uso no Tkinter.

        partes: pedacos do caminho dentro de assets/visuais.
        tamanho: tupla (largura, altura) ou None.
        """
        chave = (partes, tamanho)
        if chave not in self._cache:
            self._cache[chave] = ImageTk.PhotoImage(self.carregar_imagem(*partes, tamanho=tamanho))
        return self._cache[chave]

    def carregar_fundo(self, nome_arquivo, tamanho):
        """Carrega uma imagem de assets/fundos com o credito inferior removido."""
        chave = ("fundos", nome_arquivo, tamanho)
        if chave not in self._cache:
            imagem = self.carregar_fundo_sem_credito(nome_arquivo)
            imagem = imagem.resize(tamanho, Image.LANCZOS)
            self._cache[chave] = ImageTk.PhotoImage(imagem)
        return self._cache[chave]

    def carregar_fundo_sem_credito(self, nome_arquivo):
        """Abre um fundo e corta a faixa inferior do credito de IA."""
        caminho = self.fundos_dir / nome_arquivo
        imagem = Image.open(str(caminho)).convert("RGBA")
        corte = min(CORTE_RODAPE_FUNDO, imagem.height // 12)
        if corte:
            imagem = imagem.crop((0, 0, imagem.width, imagem.height - corte))
        return imagem

    def tamanho_fundo(self, nome_arquivo):
        """Retorna o tamanho do fundo depois do corte do credito inferior."""
        imagem = self.carregar_fundo_sem_credito(nome_arquivo)
        return imagem.size
