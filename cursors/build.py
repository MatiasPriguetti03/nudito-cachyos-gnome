#!/usr/bin/env python3
"""
Nudito Cursor · generador del tema de cursor «Hilo».

Cuerpo en Tinta (#241A1C) con borde Papel (#FFFDFA), plano, sin sombras,
y el hilo rojo (#CC2336) solo como detalle: la puntita que cuelga de la
flecha, el nudito en el dedo, el hilo que da la vuelta mientras espera.

Dibuja cada cursor como SVG (lienzo de 32×32), lo rasteriza con
rsvg-convert en varios tamaños y arma los archivos Xcursor a mano
(no hace falta xcursorgen).

Uso:  python3 cursors/build.py <carpeta-destino> [--preview archivo.png]
"""

import os
import shutil
import struct
import subprocess
import sys
import tempfile

TINTA = "#241A1C"
PAPEL = "#FFFDFA"
HILO = "#CC2336"

SIZES = (24, 32, 48, 64, 96)
ANIM_FRAMES = 24          # una vuelta del hilo
ANIM_DELAY_MS = 50        # 24 × 50 ms = 1,2 s por vuelta: calmo, sin apuro

# --------------------------------------------------------------------------
# Piezas de dibujo (coordenadas en un lienzo de 32×32)
# --------------------------------------------------------------------------

ARROW = "M5 3.5 L5 24.5 L10.2 19.6 L13.6 27.2 L17.2 25.6 L13.9 18.2 L21 18.2 Z"

HAND = ("M11 14 L11 5.6 a2 2 0 0 1 4 0 L15 12.5 L15 11.4 a2 2 0 0 1 4 0 "
        "L19 13 L19 12.4 a2 2 0 0 1 4 0 L23 14 L23 13.6 a2 2 0 0 1 4 0 "
        "L27 21 C27 26 24 29 19.5 29 L17.5 29 C14.5 29 12.8 27.6 11.2 25.2 "
        "L7.3 19.4 a2 2 0 0 1 3.2 -2.4 Z")

OUT_W = 1.6      # borde Papel de las formas rellenas
LINE_W = 2.2     # trazo Tinta de las formas de línea
HALO_W = 4.6     # trazo Papel debajo de las líneas (hace de borde)


def svg(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" '
            f'viewBox="0 0 32 32">{body}</svg>')


def filled(d, fill=TINTA, stroke=PAPEL, width=OUT_W):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width}" stroke-linejoin="round"/>')


def lines(d, color=TINTA, width=LINE_W, halo=HALO_W, cap="round"):
    """Trazo con borde Papel: primero el halo ancho, después la línea."""
    return (f'<path d="{d}" fill="none" stroke="{PAPEL}" stroke-width="{halo}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round"/>')


def knot(cx, cy, r=1.9, ring=True):
    s = f' stroke="{PAPEL}" stroke-width="1"' if ring else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{HILO}"{s}/>'


def arrow(tail=True):
    body = filled(ARROW)
    if tail:
        # la puntita de hilo que cuelga, apenas ondulada, con su nudito
        body += (f'<path d="M14.6 26.6 q3 3 5.5 1.2 t5.4 1.6" fill="none" '
                 f'stroke="{HILO}" stroke-width="1.6" stroke-linecap="round"/>'
                 + knot(14.6, 26.4, 2.0))
    return body


def spinner(cx, cy, r, angle, ring_w=1.6, arc_w=2.6):
    """Círculo Tinta con el hilo rojo dando la vuelta y su nudito en la punta."""
    import math
    ri = r * 0.62
    a0 = math.radians(angle - 90)
    a1 = math.radians(angle - 90 + 110)
    x0, y0 = cx + ri * math.cos(a0), cy + ri * math.sin(a0)
    x1, y1 = cx + ri * math.cos(a1), cy + ri * math.sin(a1)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{TINTA}" '
            f'stroke="{PAPEL}" stroke-width="{ring_w}"/>'
            f'<path d="M{x0:.2f} {y0:.2f} A{ri} {ri} 0 0 1 {x1:.2f} {y1:.2f}" '
            f'fill="none" stroke="{HILO}" stroke-width="{arc_w}" '
            f'stroke-linecap="round"/>'
            f'<circle cx="{x1:.2f}" cy="{y1:.2f}" r="{arc_w * 0.85:.2f}" '
            f'fill="{HILO}" stroke="{TINTA}" stroke-width="0.8"/>')


def badge(inner):
    """Chapita Papel con borde Tinta, abajo a la derecha de la flecha."""
    return (f'<circle cx="24.5" cy="24.5" r="6.2" fill="{PAPEL}" '
            f'stroke="{TINTA}" stroke-width="1.4"/>' + inner)


def double_arrow(rotate=0, bar=False):
    g = (lines("M8 16 H24")
         + filled("M3.5 16 L9.5 10.5 L9.5 21.5 Z", width=OUT_W)
         + filled("M28.5 16 L22.5 10.5 L22.5 21.5 Z", width=OUT_W))
    if bar:
        g += lines("M16 7.5 V24.5", color=HILO, width=2.4)
    return f'<g transform="rotate({rotate} 16 16)">{g}</g>'


def four_arrows():
    g = lines("M16 7 V25 M7 16 H25")
    for rot in (0, 90, 180, 270):
        g += (f'<g transform="rotate({rot} 16 16)">'
              + filled("M16 2.8 L21 8.6 L11 8.6 Z") + '</g>')
    return g + knot(16, 16, 2.1)


HAND_BOTTOM = ("L27 21 C27 26 24 29 19.5 29 L17.5 29 C14.5 29 12.8 27.6 "
               "11.2 25.2 L7.3 19.4 a2 2 0 0 1 3.2 -2.4 Z")


def open_hand():
    """Misma silueta que la mano del puntero, con los cuatro dedos arriba."""
    return filled("M11 15 L11 8.6 a2 2 0 0 1 4 0 L15 15 L15 6.6 a2 2 0 0 1 4 0 "
                  "L19 15 L19 7.6 a2 2 0 0 1 4 0 L23 15.5 L23 10.4 "
                  "a2 2 0 0 1 4 0 " + HAND_BOTTOM)


def fist():
    """La misma mano con los dedos doblados."""
    return filled("M11 15 L11 13 a2 2 0 0 1 4 0 L15 15 L15 12.2 a2 2 0 0 1 4 0 "
                  "L19 15 L19 12.6 a2 2 0 0 1 4 0 L23 15.5 L23 13.8 "
                  "a2 2 0 0 1 4 0 " + HAND_BOTTOM)


def magnifier(minus=False):
    g = (lines("M18.4 18.4 L26.5 26.5", width=4, halo=6.4)
         + f'<circle cx="13" cy="13" r="7.4" fill="{PAPEL}" stroke="{PAPEL}" '
           f'stroke-width="{HALO_W + 1}"/>'
         + f'<circle cx="13" cy="13" r="7.4" fill="{PAPEL}" stroke="{TINTA}" '
           f'stroke-width="2.4"/>')
    sign = "M9.6 13 H16.4" if minus else "M9.6 13 H16.4 M13 9.6 V16.4"
    g += (f'<path d="{sign}" stroke="{HILO}" stroke-width="2" '
          f'stroke-linecap="round"/>')
    if not minus:
        g += knot(13, 13, 1.3, ring=False)
    return g


# --------------------------------------------------------------------------
# Catálogo: nombre principal → (dibujo, hotspot en el lienzo 32, alias)
# El dibujo es una función que recibe el número de cuadro (animaciones).
# --------------------------------------------------------------------------

def still(body):
    return lambda _f: svg(body)


CURSORS = {
    "default": (still(arrow()), (5, 4),
                ["left_ptr", "arrow", "top_left_arrow", "dnd-move",
                 "center_ptr"]),
    "right_ptr": (still(f'<g transform="translate(32 0) scale(-1 1)">'
                        f'{arrow()}</g>'), (27, 4), []),
    "pointer": (still(filled(HAND)
                      # el hilo atado en el dedo, con su nudito
                      + f'<path d="M11.2 9.4 H14.8" stroke="{HILO}" '
                        f'stroke-width="1.7" stroke-linecap="round"/>'
                      + knot(15.4, 9.4, 1.5)),
                (13, 4.5),
                ["hand", "hand1", "hand2", "pointing_hand",
                 "e29285e634086352946a0e7090d73106",
                 "9d800788f1b08800ae810202380a0822"]),
    "text": (still(lines("M12.4 6.5 q3.6 0 3.6 2.6 q0 -2.6 3.6 -2.6 "
                         "M16 9.1 V22.9 "
                         "M12.4 25.5 q3.6 0 3.6 -2.6 q0 2.6 3.6 2.6")
                   + knot(16, 16, 1.7)),
             (16, 16), ["xterm", "ibeam"]),
    "vertical-text": (still('<g transform="rotate(90 16 16)">'
                            + lines("M12.4 6.5 q3.6 0 3.6 2.6 q0 -2.6 3.6 -2.6 "
                                    "M16 9.1 V22.9 "
                                    "M12.4 25.5 q3.6 0 3.6 -2.6 q0 2.6 3.6 2.6")
                            + '</g>' + knot(16, 16, 1.7)),
                      (16, 16), []),
    "wait": (lambda f: svg(spinner(16, 16, 11, f * 360 / ANIM_FRAMES)),
             (16, 16), ["watch"]),
    "progress": (lambda f: svg(arrow(tail=False)
                               + spinner(24, 24, 6.6, f * 360 / ANIM_FRAMES,
                                         ring_w=1.4, arc_w=1.8)),
                 (5, 4),
                 ["left_ptr_watch", "half-busy",
                  "3ecb610c1bf2410f44200f48c40d3599",
                  "08e8e1c95fe2fc01f976f1e063a24ccd"]),
    "help": (still(arrow(tail=False) + badge(
                f'<path d="M22.4 22.7 q0 -2.4 2.2 -2.4 q2.2 0 2.2 2.1 '
                f'q0 1.4 -1.5 2 q-0.7 0.3 -0.7 1.2 v0.3" fill="none" '
                f'stroke="{TINTA}" stroke-width="1.6" stroke-linecap="round"/>'
                f'<circle cx="24.6" cy="28" r="1" fill="{HILO}"/>')),
             (5, 4),
             ["question_arrow", "whats_this", "left_ptr_help", "dnd-ask",
              "5c6cd98b3f3ebcb1f9c7f1c204630408",
              "d9ce0ab605698f320427677b458ad60b"]),
    "context-menu": (still(arrow(tail=False)
                           + f'<rect x="18.2" y="17.6" width="12" height="12.6" '
                             f'rx="3" fill="{PAPEL}" stroke="{TINTA}" '
                             f'stroke-width="1.4"/>'
                           + f'<path d="M21.2 21.4 H27.2" stroke="{HILO}" '
                             f'stroke-width="1.5" stroke-linecap="round"/>'
                           + f'<path d="M21.2 24.2 H27.2 M21.2 27 H25.4" '
                             f'stroke="{TINTA}" stroke-width="1.5" '
                             f'stroke-linecap="round"/>'),
                     (5, 4), []),
    # el + de Nudito: dos hilos con un nudito al medio
    "copy": (still(arrow(tail=False) + badge(
                f'<path d="M21.3 24.5 H27.7 M24.5 21.3 V27.7" '
                f'stroke="{HILO}" stroke-width="1.8" stroke-linecap="round"/>'
                + knot(24.5, 24.5, 1.4, ring=False))),
             (5, 4),
             ["dnd-copy", "1081e37283d90000800003c07f3ef6bf",
              "6407b0e94181790501fd1e167b474872",
              "b66166c04f8c3109214a4fbd64a50fc8"]),
    "alias": (still(arrow(tail=False) + badge(
                 f'<path d="M21.6 27.4 q0 -4.6 4.4 -4.6" fill="none" '
                 f'stroke="{TINTA}" stroke-width="1.6" stroke-linecap="round"/>'
                 f'<path d="M25.4 20.4 L28.4 22.8 L25.4 25.2 Z" fill="{TINTA}" '
                 f'stroke="{TINTA}" stroke-width="0.6" stroke-linejoin="round"/>')),
              (5, 4),
              ["dnd-link", "link", "640fb0e74195791501fd1ed57b41487f",
               "3085a0e285430894940527032f8b26df",
               "a2a266d0498c3104214a47bd64ab0fc8"]),
    "crosshair": (still(lines("M16 4 V12 M16 20 V28 M4 16 H12 M20 16 H28")
                        + knot(16, 16, 2.1)),
                  (16, 16), ["cross", "tcross", "cross_reverse"]),
    "cell": (still(lines("M16 7 V25 M7 16 H25", width=4.4, halo=7.4)
                   + knot(16, 16, 1.6, ring=False)),
             (16, 16), ["plus"]),
    "move": (still(four_arrows()), (16, 16),
             ["fleur", "size_all", "all-scroll", "all-resize",
              "4498f0e0c1937ffe01fd06f973665830",
              "9081237383d90e509aa00f00170e968f"]),
    "grab": (still(open_hand()), (16, 16), ["openhand"]),
    "grabbing": (still(fist()), (16, 16),
                 ["closedhand", "dnd-none",
                  "fcf21c00b30f7e3f83fe0dfd12e71cff"]),
    # sin rojo: no es una alarma, solo «acá no»
    "not-allowed": (still(lines("M9.2 22.8 L22.8 9.2", width=2.8, halo=5.4)
                          + f'<circle cx="16" cy="16" r="9.6" fill="none" '
                            f'stroke="{PAPEL}" stroke-width="5.4"/>'
                          + f'<circle cx="16" cy="16" r="9.6" fill="none" '
                            f'stroke="{TINTA}" stroke-width="2.8"/>'
                          + f'<path d="M9.2 22.8 L22.8 9.2" stroke="{TINTA}" '
                            f'stroke-width="2.8" stroke-linecap="round"/>'),
                    (16, 16),
                    ["no-drop", "crossed_circle", "forbidden", "circle",
                     "X_cursor", "pirate",
                     "03b6e0fcb3499374a867c041f52298f0"]),
    "zoom-in": (still(magnifier()), (13, 13),
                ["f41c0e382c94c0958e07017e42b00462"]),
    "zoom-out": (still(magnifier(minus=True)), (13, 13),
                 ["f41c0e382c97c0938e07017e42800402"]),
    "ew-resize": (still(double_arrow(0)), (16, 16),
                  ["e-resize", "w-resize", "left_side", "right_side",
                   "sb_h_double_arrow", "h_double_arrow", "size_hor",
                   "14fef782d02440884392942c11205230"]),
    "ns-resize": (still(double_arrow(90)), (16, 16),
                  ["n-resize", "s-resize", "top_side", "bottom_side",
                   "sb_v_double_arrow", "v_double_arrow", "size_ver",
                   "00008160000006810000408080010102"]),
    "nwse-resize": (still(double_arrow(45)), (16, 16),
                    ["nw-resize", "se-resize", "top_left_corner",
                     "bottom_right_corner", "size_fdiag", "bd_double_arrow",
                     "c7088f0f3e6c8088236ef8e1e3e70000"]),
    "nesw-resize": (still(double_arrow(-45)), (16, 16),
                    ["ne-resize", "sw-resize", "top_right_corner",
                     "bottom_left_corner", "size_bdiag", "fd_double_arrow",
                     "fcf1c3c7cd4491d801f1e1c78f100000"]),
    "col-resize": (still(double_arrow(0, bar=True)), (16, 16),
                   ["split_h", "028006030e0e7ebffc7f7070c0600140"]),
    "row-resize": (still(double_arrow(90, bar=True)), (16, 16),
                   ["split_v", "2870a09082c103050810ffdffffe0204"]),
}

ANIMATED = {"wait", "progress"}

# --------------------------------------------------------------------------
# Rasterizado y formato Xcursor
# --------------------------------------------------------------------------


def rasterize(svg_text, size, tmp):
    from PIL import Image
    src = os.path.join(tmp, "c.svg")
    dst = os.path.join(tmp, "c.png")
    with open(src, "w") as f:
        f.write(svg_text)
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size),
                    src, "-o", dst], check=True)
    return Image.open(dst).convert("RGBA")


def argb_premultiplied(img):
    out = bytearray()
    raw = img.tobytes()  # RGBA
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        out += struct.pack("<I", (a << 24)
                           | ((r * a // 255) << 16)
                           | ((g * a // 255) << 8)
                           | (b * a // 255))
    return bytes(out)


def write_xcursor(path, images):
    """images: lista de (tamaño_nominal, PIL.Image, xhot, yhot, delay_ms)."""
    header_size, toc_entry = 16, 12
    image_header = 36
    chunk_type = 0xFFFD0002
    pos = header_size + toc_entry * len(images)
    toc, chunks = b"", b""
    for nominal, img, xhot, yhot, delay in images:
        w, h = img.size
        toc += struct.pack("<III", chunk_type, nominal, pos)
        chunk = struct.pack("<IIIIIIIII", image_header, chunk_type, nominal, 1,
                            w, h, xhot, yhot, delay) + argb_premultiplied(img)
        chunks += chunk
        pos += len(chunk)
    with open(path, "wb") as f:
        f.write(b"Xcur" + struct.pack("<III", header_size, 0x10000,
                                      len(images)))
        f.write(toc + chunks)


def hotspot(xy, size):
    x, y = xy
    k = size / 32
    return (min(size - 1, max(0, round(x * k))),
            min(size - 1, max(0, round(y * k))))


def build(dest):
    cursors_dir = os.path.join(dest, "cursors")
    if os.path.isdir(cursors_dir):
        shutil.rmtree(cursors_dir)
    os.makedirs(cursors_dir)

    with tempfile.TemporaryDirectory() as tmp:
        for name, (draw, hot, aliases) in CURSORS.items():
            frames = ANIM_FRAMES if name in ANIMATED else 1
            delay = ANIM_DELAY_MS if name in ANIMATED else 0
            images = []
            for size in SIZES:
                xh, yh = hotspot(hot, size)
                for f in range(frames):
                    images.append((size, rasterize(draw(f), size, tmp),
                                   xh, yh, delay))
            write_xcursor(os.path.join(cursors_dir, name), images)
            for alias in aliases:
                os.symlink(name, os.path.join(cursors_dir, alias))

    theme = ("[Icon Theme]\nName=Nudito Cursor\n"
             "Comment=Cursor Nudito: Tinta con el hilo rojo\n"
             "Inherits=Adwaita\n")
    for fname in ("index.theme", "cursor.theme"):
        with open(os.path.join(dest, fname), "w") as f:
            f.write(theme)


def preview(path):
    """Lámina con todos los cursores sobre Papel y sobre Oscuro."""
    from PIL import Image
    names = list(CURSORS)
    cell, cols, scale = 72, 9, 48
    rows = (len(names) + cols - 1) // cols
    W = cols * cell
    img = Image.new("RGB", (W, rows * cell * 2), "#FAF5F0")
    img.paste("#1B1416", (0, rows * cell, W, rows * cell * 2))
    with tempfile.TemporaryDirectory() as tmp:
        for i, name in enumerate(names):
            draw = CURSORS[name][0]
            frame = 4 if name in ANIMATED else 0
            c = rasterize(draw(frame), scale, tmp)
            x = (i % cols) * cell + (cell - scale) // 2
            y = (i // cols) * cell + (cell - scale) // 2
            img.paste(c, (x, y), c)
            img.paste(c, (x, y + rows * cell), c)
    img.save(path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if shutil.which("rsvg-convert") is None:
        sys.exit("Falta rsvg-convert (paquete librsvg).")
    if args[0] == "--preview":
        preview(args[1])
    else:
        build(args[0])
        if "--preview" in args:
            preview(args[args.index("--preview") + 1])
        print(f"✓ Nudito Cursor generado en {args[0]}")
