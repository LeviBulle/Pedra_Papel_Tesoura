# Pedra, Papel e Tesoura

Jogo de Pedra, Papel e Tesoura feito em Python com interface grafica usando Tkinter e audio com Pygame.

O jogador cria um usuario, entra com senha e enfrenta a CPU em partidas melhor de 3. O jogo salva o progresso localmente, incluindo vitorias, derrotas, XP e level.

## Funcionalidades

- Interface grafica com Tkinter.
- Cadastro e login de usuario.
- Partidas contra a CPU em melhor de 3 rounds.
- Empates nao encerram o round: o round continua ate alguem vencer.
- Contagem regressiva `Jo`, `Ken`, `PO!`.
- Representacao visual com emojis para Pedra, Papel e Tesoura.
- Tela final de partida com a mensagem `finalize ele!`.
- Sistema de XP e level.
- Barra de progresso de XP para o proximo level.
- Leaderboard ordenado por level e experiencia.
- Musicas em loop para menu, gameplay e leaderboard.
- Efeitos sonoros para clique, empate, vitoria e derrota.
- Tela de volume para controlar musica e efeitos separadamente.
- Dados salvos automaticamente em `usuarios.json`.

## Requisitos

- Python 3 instalado.
- Bibliotecas `emoji` e `pygame`.

Para instalar as bibliotecas:

```bash
pip install emoji pygame
```

## Como Executar

No terminal, dentro da pasta do projeto, rode:

```bash
python main.py
```

## Como Jogar

1. Abra o jogo.
2. Crie um usuario ou entre com um usuario ja cadastrado.
3. Clique em `Jogar`.
4. Escolha entre Pedra, Papel ou Tesoura.
5. Aguarde a contagem `Jo`, `Ken`, `PO!`.
6. Venca 2 rounds antes da CPU para ganhar a partida.
7. Acompanhe seu XP, level e posicao no leaderboard.

## Regras da Partida

A partida funciona em melhor de 3:

- Quem vencer 2 rounds primeiro vence a partida.
- Se houver empate em um round, o placar da partida nao muda.
- O mesmo round continua ate o jogador ou a CPU vencer.

## Sistema de XP

O XP ganho ou perdido depende do desempenho na partida:

- Vitoria por `2x0`: `+30 XP`.
- Vitoria por `2x1`: `+20 XP`.
- Derrota por `1x2`: `-10 XP`.
- Derrota por `0x2`: `-20 XP`.

O XP nao fica negativo. Se o jogador perder XP abaixo de zero, o valor permanece em `0`.

## Sistema de Level

O level e calculado a partir do XP total. A cada level, a quantidade de XP necessaria para o proximo aumenta, deixando a progressao mais desafiadora.

A barra de XP mostra quanto falta para atingir o proximo level.

## Audio

Os arquivos de audio ficam em `assets/audio`:

- `menu_music.wav`: musica do menu.
- `gameplay_music.wav`: musica da tela de jogo.
- `leaderboard_music.wav`: musica do leaderboard.
- `click.wav`: efeito de clique.
- `empate.wav`: efeito de empate.
- `voce_venceu.wav`: efeito de round vencido.
- `voce_perdeu.wav`: efeito de round perdido.

Na tela `Volume`, o jogador pode ajustar musica e efeitos separadamente.

## Arquivos do Projeto

- `main.py`: codigo principal do jogo.
- `usuarios.json`: arquivo usado para salvar usuarios, senhas protegidas por hash, estatisticas, XP e progresso.
- `assets/audio`: arquivos de musica e efeitos sonoros.
- `assets/imagens`: pasta reservada para imagens futuras.
- `README.md`: documentacao do projeto.

## Observacao Sobre os Dados

As senhas nao sao salvas em texto puro. O jogo usa `salt` e `hash` para armazenar as senhas no arquivo `usuarios.json`.
