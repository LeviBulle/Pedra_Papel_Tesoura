from pathlib import Path

from PIL import Image, ImageTk


class VisualAssetLoader:
    """Carrega imagens visuais usando caminhos relativos ao projeto."""

    def __init__(self, base_dir=None):
        """Define a pasta base do projeto.

        base_dir: pasta raiz do projeto. Se vier None, usa a pasta deste arquivo.
        """
        self.base_dir = Path(base_dir or Path(__file__).resolve().parent)
        self.assets_dir = self.base_dir / "assets" / "visuais"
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
