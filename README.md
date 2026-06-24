# Pedra, Papel e Tesoura

Jogo de Pedra, Papel e Tesoura feito em Python com interface grafica usando Tkinter.

O jogador cria um usuario, entra com senha e joga contra o computador. O sistema salva a pontuacao de cada usuario em um ranking local.

## Funcionalidades

- Interface grafica com Tkinter.
- Cadastro de usuario com nome e senha.
- Login de usuario.
- Jogo contra a CPU com as opcoes Pedra, Papel e Tesoura.
- Contagem regressiva `Jo`, `Ken`, `PO!`.
- Representacao visual com emojis:
  - Pedra: ✊
  - Papel: ✋
  - Tesoura: ✌
- Placar atualizado em tempo real.
- Ranking local com pontos, vitorias, empates, derrotas e partidas.
- Dados salvos automaticamente no arquivo `usuarios.json`.

## Requisitos

- Python 3 instalado.
- Biblioteca `emoji`.

Para instalar a biblioteca:

```bash
pip install emoji
```

## Como executar

No terminal, dentro da pasta do projeto, rode:

```bash
python main.py
```

## Como jogar

1. Abra o jogo.
2. Crie um usuario ou entre com um usuario ja cadastrado.
3. Clique em `Jogar`.
4. Escolha entre Pedra, Papel ou Tesoura.
5. Aguarde a contagem `Jo`, `Ken`, `PO!`.
6. Veja o resultado e escolha se deseja continuar ou parar.

## Pontuacao

- Vitoria: 3 pontos.
- Empate: 1 ponto.
- Derrota: 0 pontos.

## Arquivos do projeto

- `main.py`: codigo principal do jogo.
- `usuarios.json`: arquivo criado/usado pelo jogo para salvar usuarios, senhas protegidas por hash e pontuacoes.
- `README.md`: documentacao do projeto.

## Observacao sobre os dados

As senhas nao sao salvas em texto puro. O jogo usa `salt` e `hash` para armazenar as senhas no arquivo `usuarios.json`.
