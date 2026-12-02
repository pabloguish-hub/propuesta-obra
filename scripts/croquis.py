"""Croquis de ubicación relativa cuando falta una ortofoto o un levantamiento."""

import argparse
from pathlib import Path
from PIL import Image, ImageDraw
from comun import leer
from imagenes import fuente


def dibujar(base, ficha):
    croquis = ficha["croquis"]
    im = Image.new("RGB", (1120, 410), "#F2F5F3")
    d = ImageDraw.Draw(im)
    d.text((24, 16), "UBICACIÓN RELATIVA", font=fuente(26), fill="#16303B")
    for item in croquis["zonas"]:
        xy = tuple(item["rect_px"])
        color = item.get("color", "#DBE6E8")
        d.rounded_rectangle(xy, 12, fill=color, outline="#38545B", width=2)
        x, y = xy[:2]
        for i, linea in enumerate(item["etiqueta"].split("\n")):
            d.text((x + 12, y + 8 + i * 31), linea, font=fuente(23), fill="#18343D")
    for p, q in croquis.get("vinculos", []):
        d.line((tuple(p), tuple(q)), fill="#38545B", width=3)
    d.text((24, 365), croquis["orientacion"], font=fuente(21), fill="#425962")
    im.save(base / "01_analisis/croquis_ubicacion.png")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("proyecto", type=Path)
    a = p.parse_args()
    dibujar(a.proyecto, leer(a.proyecto))
