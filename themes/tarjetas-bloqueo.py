#!/usr/bin/env python3
"""
Fondos de las tarjetas de la pantalla de bloqueo · dirección «Etiqueta atada».

Cada tarjeta es una etiqueta de papel que cuelga del hilo rojo por un ojal.
El fondo (grano de papel + ojal + hilo + frase) se dibuja acá, al doble de
resolución, y el CSS del tema fija el tamaño de la tarjeta para que coincida:

  tarjeta-reloj.png  428 × 300  →  .unlock-dialog-clock
  tarjeta-clave.png  428 × 416  →  .unlock-dialog .login-dialog-prompt-layout
  papel.png          mosaico     →  #panel (barra superior)

St centra la imagen de fondo en la tarjeta, así que no hace falta posicionarla.
Si cambiás estas medidas, cambiá también width/height/padding en el CSS.

Uso:  python3 themes/tarjetas-bloqueo.py     (necesita rsvg-convert y Pillow)
"""

import base64
import io
import math
import os
import random
import subprocess
import tempfile

from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
ESCALA = 2  # se dibuja al doble para pantallas con escala

W = 428
ALTO_RELOJ = 300
ALTO_CLAVE = 416

TEMAS = {
    "Nudito-Dark": dict(papel="#261D20", hilo="#E8485C", gris="#BCAEAA",
                        ojal="#120D0F", aro="#3A2E31", grano=4, fibra=14),
    "Nudito-Light": dict(papel="#FFFDFA", hilo="#CC2336", gris="#6B5D5D",
                         ojal="#E6DCD3", aro="#D9CCC2", grano=3, fibra=-10),
}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def grano_de_papel(base, amp, fibra, size=256, seed=7):
    """Mosaico repetible: ruido fino y algunas fibras cortas, muy tenues."""
    rnd = random.Random(seed)
    r0, g0, b0 = rgb(base)
    im = Image.new("RGB", (size, size))
    px = im.load()
    for y in range(size):
        for x in range(size):
            n = rnd.gauss(0, amp)
            px[x, y] = (int(r0 + n), int(g0 + n), int(b0 + n))
    fib = Image.new("L", (size, size), 0)
    fp = fib.load()
    for _ in range(140):
        x, y = rnd.randrange(size), rnd.randrange(size)
        a, largo = rnd.uniform(0, math.pi), rnd.randint(6, 18)
        for t in range(largo):
            fp[int(x + t * math.cos(a)) % size,
               int(y + t * math.sin(a)) % size] = rnd.randint(40, 90)
    fib = fib.filter(ImageFilter.GaussianBlur(0.6)).point(lambda v: int(v * 0.5))
    tono = tuple(max(0, min(255, c + fibra)) for c in (r0, g0, b0))
    return Image.composite(Image.new("RGB", (size, size), tono), im, fib)


def ojal_e_hilo(t):
    """El ojal arriba al centro y el hilo que pasa por él y sube."""
    cx = W / 2
    h = t["hilo"]
    return (
        f'<path d="M{cx - 22} -2 C{cx - 16} 12 {cx - 10} 20 {cx - 5} 27" fill="none" '
        f'stroke="{h}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M{cx + 22} -2 C{cx + 16} 12 {cx + 10} 20 {cx + 5} 27" fill="none" '
        f'stroke="{h}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="{cx}" cy="32" r="8" fill="{t["ojal"]}" stroke="{t["aro"]}" '
        f'stroke-width="2"/>'
        f'<path d="M{cx - 5} 27 Q{cx} 22 {cx + 5} 27" fill="none" stroke="{h}" '
        f'stroke-width="2.4" stroke-linecap="round"/>'
    )


def frase(t, y):
    return (f'<text x="{W / 2}" y="{y}" text-anchor="middle" font-family="DM Sans" '
            f'font-weight="600" font-size="12" letter-spacing="1.6" '
            f'fill="{t["gris"]}">SE ACUERDA POR LOS DOS</text>')


def tarjeta(t, alto, extra, destino):
    tile = io.BytesIO()
    grano_de_papel(t["papel"], t["grano"], t["fibra"]).save(tile, "PNG")
    tile64 = base64.b64encode(tile.getvalue()).decode()
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * ESCALA}" '
        f'height="{alto * ESCALA}" viewBox="0 0 {W} {alto}">'
        f'<defs><pattern id="papel" width="128" height="128" '
        f'patternUnits="userSpaceOnUse"><image width="128" height="128" '
        f'href="data:image/png;base64,{tile64}"/></pattern></defs>'
        f'<rect width="{W}" height="{alto}" fill="url(#papel)"/>'
        f'{ojal_e_hilo(t)}{extra}</svg>'
    )
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(svg)
        src = f.name
    try:
        subprocess.run(["rsvg-convert", src, "-o", destino], check=True)
    finally:
        os.unlink(src)


def main():
    for tema, t in TEMAS.items():
        carpeta = os.path.join(AQUI, tema, "gnome-shell")
        tarjeta(t, ALTO_RELOJ, "", os.path.join(carpeta, "tarjeta-reloj.png"))
        tarjeta(t, ALTO_CLAVE, frase(t, ALTO_CLAVE - 24),
                os.path.join(carpeta, "tarjeta-clave.png"))
        # mosaico para la barra superior (se repite)
        grano_de_papel(t["papel"], t["grano"], t["fibra"]).save(
            os.path.join(carpeta, "papel.png"))
        print(f"✓ {tema}: tarjeta-reloj.png, tarjeta-clave.png y papel.png")


if __name__ == "__main__":
    main()
