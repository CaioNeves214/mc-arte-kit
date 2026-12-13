"""Métricas puras sobre pixels. Sem E/S, sem regras: as regras (P##) usam estas medidas.

Definições (calibradas contra os PNGs vanilla do 1.21.1; ver `calibrar.py`):
- opaco: pixel com alfa > 0.
- cores: RGB distintos entre os opacos (o alfa não conta).
- alfa parcial: algum pixel com 0 < alfa < 255.
- órfão: pixel opaco cuja cor RGBA difere da de todos os vizinhos (8 vizinhos, dentro da
  imagem; vizinho transparente também difere). `fracao_orfaos` = órfãos / opacos.
- contraste: máximo - mínimo da luminância (Rec. 709, 0..255) entre os opacos.
- ocupação: opacos / total de pixels.
- luz diagonal: luminância média da metade superior esquerda menos a da inferior direita
  (corte pela anti-diagonal; a própria diagonal fica de fora). Positivo = luz de cima/esquerda.
- percentil: posto mais próximo (nearest-rank), o que a calibração usa.
"""

import math

VIZINHOS_8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def luminancia(p):
    return 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]


def percentil(valores, p):
    """Nearest-rank: o menor valor tal que ao menos p dos dados ficam nele ou abaixo."""
    v = sorted(valores)
    if not v:
        raise ValueError("percentil de lista vazia")
    return v[max(0, math.ceil(p * len(v)) - 1)]


def opacos(img):
    return [p for p in img.pixels if p[3] > 0]


def vazia(img):
    return not any(p[3] > 0 for p in img.pixels)


def cores(img):
    return len({p[:3] for p in img.pixels if p[3] > 0})


def alfa_parcial(img):
    return any(0 < p[3] < 255 for p in img.pixels)


def contagem_orfaos(img):
    w, h, pix = img.largura, img.altura, img.pixels
    n = 0
    for y in range(h):
        for x in range(w):
            p = pix[y * w + x]
            if p[3] == 0:
                continue
            orfao = True
            for dx, dy in VIZINHOS_8:
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and pix[v * w + u] == p:
                    orfao = False
                    break
            n += orfao
    return n


def fracao_orfaos(img):
    ops = sum(1 for p in img.pixels if p[3] > 0)
    return contagem_orfaos(img) / ops if ops else 0.0


def contraste(img):
    lum = [luminancia(p) for p in img.pixels if p[3] > 0]
    return max(lum) - min(lum) if lum else 0.0


def ocupacao(img):
    return sum(1 for p in img.pixels if p[3] > 0) / (img.largura * img.altura)


def luz_diagonal(img):
    """Diferença de luminância (superior esquerda - inferior direita); None se faltar metade."""
    w, h = img.largura, img.altura
    corte = (w + h - 2) / 2
    a, b = [], []
    for y in range(h):
        for x in range(w):
            p = img.pixels[y * w + x]
            if p[3] == 0:
                continue
            s = x + y
            if s < corte:
                a.append(luminancia(p))
            elif s > corte:
                b.append(luminancia(p))
    if not a or not b:
        return None
    return sum(a) / len(a) - sum(b) / len(b)


def medir(img):
    """Todas as métricas de uma imagem não vazia, num dicionário."""
    return {
        "cores": cores(img),
        "alfa_parcial": alfa_parcial(img),
        "orfaos": fracao_orfaos(img),
        "contraste": contraste(img),
        "ocupacao": ocupacao(img),
        "luz": luz_diagonal(img),
    }
