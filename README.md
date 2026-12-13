# mc-arte-kit

Kit de direção de arte para mods de Minecraft: regras, validador, hooks e agentes que
barram textura ou modelo fora do padrão. Só usa a biblioteca padrão do Python (3.11+).

Estado: **F1 (núcleo 2D)**. Faltam regras P/R/C, prancha, aprovação, hooks, regras 3D e agentes.

Este repositório não pode citar nenhum mod específico. O que é de um mod (paletas, fichas,
direção de arte, configuração) fica na pasta `arte/` do próprio mod.

## Conceito

A textura é **texto**: uma *ficha* (`.toml`) com uma grade de símbolos, e cada símbolo aponta
para um tom de uma rampa da *paleta* da família (`metal.3` = 3º tom, do escuro ao claro).
Cor fora da paleta e pixel fora da grade não existem por construção. `.` é transparente.

## Comandos

```bash
python3 arte.py compilar arte/fichas/item/exemplo.toml     # ficha -> PNG(s) em build/arte/compilado
python3 arte.py decompor x.png --id item/x --perfil item --saida DIR   # PNG -> ficha + paleta
python3 arte.py calibrar [--jar JAR] [--saida arte/vanilla.json]       # mede o vanilla (só estatísticas)
```

`compilar` gera, conforme a ficha: um PNG; uma tira vertical + `.png.mcmeta` (`[animacao]`);
um PNG por variante (`<id>_<variante>`); 16 PNGs `<id>_dir00..15` (`[direcoes]`).

### 16 direções

`quadro i` = peça girada `i × 22,5°` no sentido horário. Com `luz = "neutra"` e a base de 0°
simétrica, bastam 3 `[[quadro]]` (0°, 22,5°, 45°): os 13 restantes saem por espelho e giro
de 90°, que preservam a grade (o giro leva o quadro `i` ao `i+4`). Com luz direcional ou forma
assimétrica, desenhe os 16. Rotação livre de pixel art é proibida.

### Medidas (`artekit/medidas.py`)

Cores = RGB distintos entre os pixels com alfa > 0. Órfão = pixel opaco cuja cor difere da de
todos os 8 vizinhos; `orfaos` é a fração de opacos. Contraste = máx − mín da luminância
(Rec. 709). Luz = luminância da metade superior esquerda − inferior direita. Percentis são
*nearest-rank*. Essas definições reproduzem a tabela de calibração do plano.

## Testes

```bash
python3 -m unittest                                   # sintéticos; os do vanilla são pulados
ARTE_MOD_DIR=/caminho/do/mod python3 -m unittest      # inclui tabela vanilla e ida e volta de 605 itens
# ou ARTE_VANILLA_JAR=/caminho/do/client-extra.jar
```
