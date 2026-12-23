#!/usr/bin/env python3
"""Convierte un feature graphic de Google Play (1024x500) en portada 16:9 para las
tarjetas de "Proyectos destacados" del portafolio.

La tarjeta usa `aspect-ratio:16/9` + `object-fit:cover`: un banner 2.05:1 pierde
~68 px de cada lado (el borde de las piladoras de texto y el anillo decorativo).
Aqui no se recorta nada: se anade una banda arriba y otra abajo que continuan el
color del borde columna a columna, de modo que el banner completo cabe sin costura.

Uso:
    python tools/fit_cover_169.py <entrada.png> <salida.jpg> [--max-kb 150]
"""
import argparse
import io
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def edge_band(im, side, height):
    """Banda que continua el color de la fila de borde, columna a columna."""
    n = 3  # media de las 3 filas de borde: anula el ruido sin inventar color
    strip = im.crop((0, 0, im.width, n)) if side == "top" else im.crop((0, im.height - n, im.width, im.height))
    row = strip.resize((im.width, 1), Image.BOX)
    return row.resize((im.width, height), Image.NEAREST)


def fit_169(im):
    """Devuelve (imagen 16:9, alto de banda superior) sin perder contenido."""
    w, h = im.size
    th = round(w * 9 / 16)
    if th < h:  # mas alta que 16:9: recorte centrado
        top = (h - th) // 2
        return im.crop((0, top, w, top + th)), 0
    band = th - h
    top = band // 2
    out = Image.new("RGB", (w, th))
    if top:
        out.paste(edge_band(im, "top", top), (0, 0))
    out.paste(im, (0, top))
    if band - top:
        out.paste(edge_band(im, "bottom", band - top), (0, top + h))
    return out, top


def encode(out, max_kb):
    """Mayor calidad que quepa en el presupuesto; 4:4:4 primero (bordes de color limpios)."""
    for sub in (0, 2):
        for q in range(90, 59, -2):
            buf = io.BytesIO()
            out.save(buf, "JPEG", quality=q, subsampling=sub, optimize=True, progressive=True)
            kb = len(buf.getvalue()) / 1024
            if kb <= max_kb:
                return buf.getvalue(), q, sub, kb
    raise SystemExit("No cabe en el presupuesto de tamano: baja --max-kb o el ancho")


def main():
    ap = argparse.ArgumentParser(description="Feature graphic de Play -> portada 16:9")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--max-kb", type=int, default=150)
    a = ap.parse_args()
    im = Image.open(a.src).convert("RGB")
    out, band = fit_169(im)
    data, q, sub, kb = encode(out, a.max_kb)
    with open(a.dst, "wb") as f:
        f.write(data)
    print("origen : %dx%d" % im.size)
    print("salida : %dx%d  banda superior %d px" % (out.width, out.height, band))
    print("jpeg   : calidad %d  subsampling %s  %.0f KB" % (q, "4:4:4" if sub == 0 else "4:2:0", kb))


if __name__ == "__main__":
    main()
