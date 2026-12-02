"""Inventario local con metadatos de todas las hojas y clasificación revisable."""

import argparse
import csv
from pathlib import Path
import pymupdf

from comun import SKILL, config, ruta


def inventariar(carpeta, destino):
    cols = ["archivo", "hojas", "disciplina", "vineta", "escala", "hoja_mm"]
    anteriores = {}
    if destino.exists():
        with destino.open(encoding="utf-8-sig", newline="") as f:
            anteriores = {r["archivo"]: r for r in csv.DictReader(f)}
    filas = []
    for p in sorted(carpeta.rglob("*")):
        if p.suffix.lower() != ".pdf":
            continue
        key = p.relative_to(carpeta).as_posix()
        with pymupdf.open(p) as doc:
            formatos = sorted(
                {
                    tuple(round(x * 25.4 / 72) for x in (pg.rect.width, pg.rect.height))
                    for pg in doc
                }
            )
            row = anteriores.get(key, dict.fromkeys(cols, "Por revisar"))
            row.update(
                archivo=key,
                hojas=len(doc),
                hoja_mm=" / ".join(f"{w} x {h}" for w, h in formatos),
            )
            filas.append(row)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", encoding="utf-8-sig", newline="") as out:
        w = csv.DictWriter(out, cols)
        w.writeheader()
        w.writerows(filas)
    print(len(filas), "PDF,", sum(r["hojas"] for r in filas), "hojas")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--carpeta", type=Path)
    p.add_argument(
        "--salida", type=Path, default=SKILL / "references/inventario_planos.csv"
    )
    a = p.parse_args()
    carpeta = a.carpeta or ruta(config()["planos_referencia"])
    if a.salida.resolve().is_relative_to(carpeta.resolve()):
        p.error("La carpeta de referencia es de solo lectura.")
    inventariar(carpeta, a.salida)
