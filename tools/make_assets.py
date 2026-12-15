#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) da saída real da demo.

Cena: observatório com cúpula aberta e telescópio apontando Órion;
no GIF o telescópio gira varrendo o céu (12 quadros).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from espaco import core
from PIL import Image, ImageDraw, ImageFont

W, H = 820, 460
OURO, CREME, AZUL_CLARO = (244, 201, 93), (232, 228, 216), (143, 163, 196)


def fonte(tamanho, negrito=False):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
                    if negrito else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def cena(d, angulo_graus):
    im = Image.new("RGB", (W, H), (7, 13, 26))
    dr = ImageDraw.Draw(im)
    for y in range(340):  # céu em degradê
        t = y / 340
        dr.line([(0, y), (W, y)],
                fill=(int(5 + 24 * t), int(9 + 38 * t), int(20 + 62 * t)))
    s = 918  # estrelas determinísticas
    for _ in range(150):
        s = (s * 1103515245 + 12345) % 2147483648
        x, y = s % W, (s // 7) % 300
        r = 1 + s % 2
        dr.ellipse([x, y, x + r, y + r], fill=(255, 255, 255))
    # constelação de Órion (dir.) e Cruzeiro do Sul (esq.)
    # Órion: ombros, cinturão (3), joelhos
    orion = [(596, 66), (700, 84), (632, 138), (650, 146), (668, 154),
             (612, 206), (692, 196)]
    for a, b in [(0, 2), (1, 4), (2, 4), (2, 5), (4, 6)]:
        dr.line([orion[a], orion[b]], fill=(125, 151, 196), width=2)
    # Cruzeiro do Sul: eixo longo + travessão
    cruzeiro = [(150, 150), (176, 216), (184, 262), (122, 204), (216, 196)]
    for a, b in [(0, 2), (3, 4)]:
        dr.line([cruzeiro[a], cruzeiro[b]], fill=(125, 151, 196), width=2)
    for x, y in orion + cruzeiro:
        dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255))
    dr.text((622, 224), "Órion", font=fonte(14), fill=AZUL_CLARO)
    dr.text((104, 274), "Cruzeiro do Sul", font=fonte(14), fill=AZUL_CLARO)
    # Lua com a iluminação real da demo (sombra deslocada)
    ilum = d["lua"]["iluminacao_pct"] / 100
    mascara = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mascara).ellipse([716, 30, 782, 96], fill=255)
    camada = Image.new("RGB", (W, H), (233, 226, 200))
    desloc = int(66 * ilum)
    ImageDraw.Draw(camada).ellipse(
        [716 - 66 + desloc, 30, 782 - 66 + desloc, 96], fill=(16, 28, 52))
    im.paste(camada, (0, 0), mascara)
    dr = ImageDraw.Draw(im)
    dr.text((749, 108), f"Lua {d['lua']['iluminacao_pct']}%",
            font=fonte(13), fill=CREME, anchor="mm")
    dr.text((34, 30), "ARA 918 · ESPAÇO", font=fonte(30, True), fill=OURO)
    dr.text((36, 68), "o céu da sua noite, calculado na sua máquina",
            font=fonte(15), fill=AZUL_CLARO)
    dr.text((36, 92), "aproximações clássicas · sem dados ao vivo · sem rede",
            font=fonte(13), fill=(109, 125, 156))
    # observatório: base, cúpula com fenda, telescópio girando
    dr.rectangle([0, 428, W, H], fill=(16, 26, 16))
    dr.rectangle([250, 348, 570, 432], fill=(62, 52, 42), outline=(30, 22, 14))
    for x in (300, 486):
        dr.rounded_rectangle([x, 376, x + 30, 414], 14, fill=OURO,
                             outline=(36, 26, 14), width=3)
    dr.rounded_rectangle([386, 372, 434, 432], 22, fill=(25, 16, 8),
                         outline=(107, 88, 54), width=3)
    dr.pieslice([256, 110, 564, 406], 180, 360, fill=(70, 83, 107),
                outline=(138, 151, 173), width=3)
    dr.polygon([(398, 348), (436, 348), (456, 158), (418, 154)], fill=(5, 9, 20))
    # telescópio: tubo de latão no ângulo do quadro
    px, py, comp = 422, 322, 196
    a = math.radians(angulo_graus)
    ex, ey = px + comp * math.cos(a), py - comp * math.sin(a)
    dr.line([(px - 26 * math.cos(a), py + 26 * math.sin(a)), (ex, ey)],
            fill=(201, 162, 77), width=30)
    dr.line([(px - 26 * math.cos(a), py + 26 * math.sin(a)), (ex, ey)],
            fill=(138, 106, 36), width=8)
    dr.ellipse([ex - 15, ey - 15, ex + 15, ey + 15], fill=(93, 71, 18))
    dr.line([(px, py), (px - 44, 372)], fill=(28, 36, 52), width=10)
    dr.line([(px, py), (px + 44, 372)], fill=(28, 36, 52), width=10)
    # placa com dados reais da demo
    dr.rounded_rectangle([24, 300, 238, 432], 10, fill=(42, 33, 19),
                         outline=(160, 125, 44), width=2)
    top = d["visiveis_top5"][0]
    linhas = ["NOITE DA DEMO", "São Paulo · 15/12 22:00",
              f"Lua {d['lua']['fase']}", f"{d['lua']['iluminacao_pct']}% · idade "
              f"{d['lua']['idade_dias']} d",
              f"visíveis: {d['visiveis_total']} de {d['catalogo_total']}",
              f"topo: {top['nome']} {top['altura_graus']}°",
              f"Sírius {d['mais_brilhante_visivel']['altura_graus']}° · mag -1,46"]
    for i, linha in enumerate(linhas):
        dr.text((38, 314 + i * 17), linha,
                font=fonte(14, i == 0), fill=OURO if i == 0 else CREME)
    dr.text((796, 444), "127.0.0.1:9180", font=fonte(13),
            fill=(109, 125, 156), anchor="rm")
    return im


def main():
    d = core.demo()
    raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    assets = os.path.join(raiz, "assets")
    os.makedirs(assets, exist_ok=True)
    cena(d, 52).save(os.path.join(assets, "print.png"))
    quadros = [cena(d, 30 + i * 4) for i in range(12)]  # telescópio varre 30°→74°
    quadros[0].save(os.path.join(assets, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=380, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
