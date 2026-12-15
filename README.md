# Operação Sentinela: O Eco do Vazio
<img width="940" height="936" alt="image" src="https://github.com/user-attachments/assets/c0e5a553-650a-4cd5-b928-437739f15ffe" />
### 1
<img width="945" height="930" alt="image" src="https://github.com/user-attachments/assets/3b170946-4ba5-4ce6-8f16-b1171404a527" />

### Celular
<img width="720" height="1370" alt="Navi_Celu" src="https://github.com/user-attachments/assets/705a746a-a886-457b-ac7d-e33be61ec6d5" />

Uma reimaginação arcade de Space Invaders em Python e Pygame. A Valkyrie-01 precisa conter cinco ondas da Frota Xylar antes que a linha de defesa orbital caia.

## Versão web

Também é possível jogar no navegador. Abra `index.html` diretamente ou sirva a pasta do projeto por um servidor HTTP local para carregar todos os sprites:

```powershell
py -m http.server 8000
```

Então acesse `http://localhost:8000`. A página não requer bibliotecas, build ou conexão externa. O áudio é sintetizado com Web Audio API após a primeira interação; recordes ficam no armazenamento local do navegador. Controles de toque aparecem em telas estreitas.

## Executar

Requer Python 3.10 ou superior e Pygame 2.

```powershell
py -m pip install pygame
py main.py
```

O jogo procura imagens na pasta `imagens/` e usa formas desenhadas se algum sprite não estiver disponível. Os efeitos e o pulso musical são sintetizados em memória com `wave` e `io.BytesIO`; o jogo continua sem áudio se o mixer ou dispositivo de som não puder ser iniciado. Não é necessário instalar NumPy nem fornecer arquivos de áudio.

## Controles

- `A` / `D` ou `←` / `→`: mover a Valkyrie-01.
- `Espaço`, `W` ou `↑`: atirar (segure para disparo cadenciado).
- `P` ou `Esc`: pausar/retomar.
- `M`: ativar ou desativar o áudio.
- `Enter` / `Espaço`: avançar da introdução e das transmissões entre ondas.
- `R`: reiniciar após vitória ou derrota.

## Recursos

- Loop com `deltaTime`, movimento limitado à tela e cadência controlada de tiros.
- Frota em marcha que desce ao tocar as bordas e acelera à medida que perde unidades.
- Scouts, flankers com trajetória vertical e unidades blindadas que exigem dois disparos.
- Barreiras que absorvem impactos e se desgastam; colisões removem cada projétil uma única vez.
- OVNI periódico, cinco power-ups temporários, partículas de impacto e cinco ondas progressivas.
- HUD com pontuação, recorde local, vidas e duração do power-up. O recorde fica em `high_score.json`.
- Introdução narrativa pulável e mensagens de rádio entre as ondas.

## História

Após séculos de silêncio, a Frota Xylar emerge da órbita lunar usando antigas transmissões de rádio como isca. A Valkyrie-01 é a última unidade de interceptação orbital; cada onda aproxima os invasores da atmosfera. Contenha a vanguarda, sobreviva ao enxame blindado e destrua o núcleo de comando para proteger o setor.

## Organização

- `telas.py`: estados, loop, regras, colisões, HUD e progressão.
- `nave.py`, `alien.py`, `laser.py`, `alien_bullets.py`: entidades e projéteis.
- `audio.py`: geração procedural e fallback silencioso.
- `story.py`: introdução e mensagens de rádio.
- `index.html`, `web/style.css`, `web/game.js`: versão web responsiva com Canvas 2D.

## Validação manual

1. Inicie com `py main.py`, avance a introdução e segure movimento e disparo por alguns segundos; a nave deve se mover suavemente sem ultrapassar as bordas.
2. Acerte invasores e barreiras: scouts caem com um tiro, blindados precisam de dois, projéteis desaparecem ao atingir alvos e as barreiras perdem segmentos.
3. Sobreviva às ondas para verificar descida/aceleração da frota, mensagem de rádio, OVNI e power-ups; confirme que vidas e pontuação continuam entre ondas.
4. Use `P`/`Esc`, `M` e `R`; confirme pausa, mute, recorde persistido em `high_score.json` e reinício.
5. Para validar fallback de áudio, remova ou renomeie temporariamente os arquivos de `Audio/` e inicie novamente. Em computador sem dispositivo de som, o jogo deve permanecer jogável em modo silencioso.
