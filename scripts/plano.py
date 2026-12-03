"""Plano vectorial A1. Coordenadas de papel en mm y geometría de modelo en m."""

import argparse
import json
from pathlib import Path

import pymupdf
from PIL import Image
from reportlab.lib.units import mm
from rotulacion import Rotulacion
from reportlab.pdfgen.canvas import Canvas

from comun import config, exigir, interno, leer, ruta, exigir_perfiles


class Papel:
    def __init__(self, canvas, estilo):
        self.c = canvas
        self.e = estilo
        self.c.setLineWidth(estilo["linea_fina_mm"] * mm)

    def linea(self, x, y, u, v):
        self.c.line(x * mm, y * mm, u * mm, v * mm)

    def caja(self, x, y, w, h):
        self.c.rect(x * mm, y * mm, w * mm, h * mm)

    def txt(self, x, y, texto, alto=3, negrita=False):
        self.c.rotulacion.escribir(self.c, x * mm, y * mm, texto, alto * mm)

    def parrafo(self, x, y, texto, ancho, alto=3):
        for linea in self.c.rotulacion.lineas(texto, alto * mm, ancho * mm):
            self.txt(x, y, linea, alto)
            y -= alto * 1.45
        return y - 2

    def cota(self, x, y, fin, valor, vertical=False):
        if vertical:
            self.c.saveState()
            self.c.translate(x * mm, y * mm)
            self.c.rotate(90)
            self.cota(0, 0, fin, valor)
            self.c.restoreState()
            return
        self.linea(x, y, x + fin, y)
        for t in (x, x + fin):
            self.linea(t - 1.5, y - 1.5, t + 1.5, y + 1.5)
            self.linea(t, y - 4, t, y + 3)
        self.txt(x + fin / 2 - 4, y + 2, valor, 2.8)

    def vineta(self, f, pl, hoja, total):
        w, h = self.e["hoja_mm"]
        m = self.e["margen_mm"]
        v = self.e["vineta_mm"]
        self.caja(m, m, w - 2 * m, h - 2 * m)
        self.linea(m, m + v, w - m, m + v)
        self.txt(m + 4, m + v - 7, "CONTROL DE REVISIONES", 3, True)
        self.txt(
            m + 4,
            m + v - 16,
            pl["revision"] + "   " + f["fecha"] + "   Emisión para revisión",
            3,
        )
        self.txt(m + 4, m + 6, f["autor"] + " · " + f["cargo"], 3)
        self.linea(164, m, 164, m + v)
        self.txt(169, m + v - 7, f["organizacion"], 3, True)
        self.parrafo(169, m + v - 15, f["titulo"], 215, 4)
        self.txt(169, m + 5, f["sector"], 3)
        self.linea(390, m, 390, m + v)
        self.txt(396, m + v - 8, pl["codigo"] + "    /    " + hoja["nombre"], 4, True)
        self.txt(396, m + v - 18, self.e["estado"], 3.2, True)
        self.txt(396, m + 6, self.e["cotas"], 3)
        self.txt(w - m - 50, m + 6, total, 3)
        logo = config().get("logo")
        if logo:
            self.c.drawImage(
                str(ruta(logo)),
                (w - m - 48) * mm,
                (m + 12) * mm,
                42 * mm,
                19 * mm,
                preserveAspectRatio=True,
                mask="auto",
            )


def geometria(p, elemento, vista, origen, k, medidas):
    def medida(eje):
        v = elemento.get(eje, 0)
        if isinstance(v, str):
            d = medidas[v]
            if d["unidad"] != "m" or not d["origen"]:
                raise ValueError(f"Se requiere medida trazable en metros: {v}")
            return d["valor"]
        return v

    def pt(a, b):
        return origen[0] + a * k, origen[1] + b * k

    tipo = elemento["tipo"]
    x, y, z = (medida(i) for i in ("x", "y", "z"))
    largo, ancho, alto = (medida(i) for i in ("largo", "ancho", "alto"))
    lado = vista in ("elevacion", "corte")
    if vista == "corte":
        x, largo = y, ancho
    u, v = pt(x, z if lado else y)
    w, h = largo * k, (alto if lado else ancho) * k

    def linea(a, b, c, d):
        p.linea(u + a * w, v + b * h, u + c * w, v + d * h)

    if tipo in (
        "radier",
        "losa",
        "fundacion",
        "caseta",
        "plataforma",
        "escalera",
        "pretil",
    ):
        if w <= 0 or h <= 0:
            raise ValueError(f"Falta dimensión de {tipo} en {vista}")
        p.c.setLineWidth(
            p.e["linea_corte_mm" if vista == "corte" else "linea_media_mm"] * mm
        )
        p.caja(u, v, w, h)
        p.c.setLineWidth(p.e["linea_fina_mm"] * mm)
        if tipo == "plataforma":
            if lado:
                linea(0, 1, 1, 1)
                linea(0, 0.92, 1, 0.92)
                linea(0, 0, 1, 0.92)
                linea(0, 0.92, 1, 0)
            else:
                for i in range(1, 10):
                    linea(i / 10, 0, i / 10, 1)
        elif tipo == "escalera":
            n = elemento["peldaños"]
            for i in range(n):
                if lado:
                    linea(i / n, i / n, (i + 1) / n, i / n)
                    linea((i + 1) / n, i / n, (i + 1) / n, (i + 1) / n)
                else:
                    linea(i / n, 0, i / n, 1)
        elif tipo == "pretil" and lado:
            linea(0, 0, 0.24, 1)
            linea(0.76, 1, 1, 0)
        elif tipo == "caseta" and lado:
            linea(0, 0.86, 0.5, 1)
            linea(0.5, 1, 1, 0.86)
        elif tipo == "fundacion" and not lado:
            linea(0, 0, 1, 1)
            linea(1, 0, 0, 1)
        if elemento.get("acotar", True):
            p.cota(u, v - elemento.get("separacion_cota_mm", 12), w, f"{largo:g} m")
            p.cota(u - 7, v, h, f"{(alto if lado else ancho):g} m", True)
    elif tipo == "baranda":
        linea(0, 1, 1, 1)
        if lado:
            linea(0, 0.5, 1, 0.5)
            linea(0, 0.08, 1, 0.08)
            for i in range(elemento["postes"]):
                t = i / max(1, elemento["postes"] - 1)
                linea(t, 0, t, 1)
    elif tipo in ("linea", "eje", "nivel", "detalle", "corte"):
        if tipo == "eje":
            p.c.setDash(4 * mm, 2 * mm)
        linea(0, 0, 1, 1)
        p.c.setDash()
        if tipo in ("eje", "detalle", "corte"):
            p.c.circle((u + w) * mm, (v + h) * mm, 3.8 * mm)
    else:
        raise ValueError("Tipo no reconocido: " + tipo)
    if elemento.get("rotulo"):
        p.txt(u + w + 3, v + h / 2, elemento["rotulo"], 2.8)


def notas(p, f, pl, x, y, ancho):
    for titulo, items in [
        ("ALCANCE", [f["solucion"]]),
        ("NOTAS GENERALES", pl["notas"]),
        ("ESTUDIOS E INSPECCIONES", f["estudios"]),
        ("SUPUESTOS Y VERIFICACIONES PENDIENTES", f["pendientes"]),
    ]:
        p.txt(x, y, titulo, 3.3, True)
        y -= 8
        for indice, item in enumerate(items, 1):
            if titulo.startswith("SUPUESTOS"):
                inicio = y + 4
                y = p.parrafo(x + 12, y, item, ancho - 14, 2.8) - 2
                p.caja(x, y, ancho, inicio - y)
                p.linea(x + 10, y, x + 10, inicio)
                p.txt(x + 2, inicio - 4, str(indice), 2.8)
                y -= 4
            else:
                y = p.parrafo(x, y, "· " + item, ancho, 3)
        y -= 8
    if y < 55:
        raise ValueError("Notas exceden la hoja. Distribuir entre láminas.")


def emitir(base, f, destino, calibracion=False):
    if not calibracion:
        exigir_perfiles(f)
        for clave in ("1", "4"):
            exigir(f, clave)
    e = json.loads(ruta(config()["plantilla"]).read_text("utf-8"))
    w, h = e["hoja_mm"]
    pl = f["plano"]
    c = Canvas(str(destino), pagesize=(w * mm, h * mm), pageCompression=1)
    base_rotulacion = e.get("rotulacion")
    if base_rotulacion is None:
        from reportlab.pdfbase import pdfmetrics

        if e.get("fuente") in pdfmetrics.standardFonts:
            base_rotulacion = {
                "fuente_pdf": e["fuente"],
                "ancho": 1,
                "inclinacion_grados": 0,
            }
        else:
            base_rotulacion = {
                "archivo": e["fuente"],
                "ancho": 1,
                "inclinacion_grados": 0,
            }
    c.rotulacion = Rotulacion({**base_rotulacion, **config().get("rotulacion", {})})
    c.setTitle(f["titulo"])
    for i, hoja in enumerate(pl["hojas"], 1):
        if hoja.get("formato") == "detalles_plataforma":
            from detalles_plataforma import emitir_detalles

            emitir_detalles(c, base, f, hoja, i, e)
            c.showPage()
            continue
        if hoja.get("formato") == "plataforma_radier":
            from vistas_plataforma import emitir_hoja

            emitir_hoja(c, base, f, hoja, i, e)
            c.showPage()
            continue
        p = Papel(c, e)
        p.vineta(f, pl, hoja, f"{i} / {len(pl['hojas'])}")
        derecha = w - e["margen_mm"] - e["ancho_notas_mm"]
        p.linea(derecha, 50, derecha, h - e["margen_mm"])
        p.txt(23, h - 30, hoja["nombre"].upper(), 5, True)
        notas(p, f, pl, derecha + 7, h - 32, e["ancho_notas_mm"] - 15)
        for detalle in hoja.get("detalles", []):
            x, y, ancho, alto = detalle["caja_mm"]
            p.txt(x, y + alto + 4, detalle["titulo"], 3.2, True)
            if detalle.get("imagen"):
                img = interno(base, detalle["imagen"])
                with Image.open(img) as fuente:
                    factor = min(ancho / fuente.width, alto / fuente.height)
                    iw, ih = fuente.width * factor, fuente.height * factor
                c.drawImage(
                    str(img),
                    x * mm,
                    (y + alto - ih) * mm,
                    iw * mm,
                    ih * mm,
                    mask="auto",
                )
            else:
                fin = p.parrafo(x, y + alto - 5, detalle["texto"], ancho, 3.2)
                if fin < y:
                    raise ValueError("Texto de detalle excede su caja.")
        for vista in hoja["vistas"]:
            ox, oy = vista["origen_mm"]
            k = 1000 / vista["escala"]
            p.txt(
                ox,
                oy + vista["titulo_dy_mm"],
                vista["nombre"].upper() + f"   /   1:{vista['escala']}",
                4,
                True,
            )
            faltantes = set(vista["ids"]) - {el["id"] for el in f["elementos"]}
            if faltantes:
                raise ValueError(f"ID de elementos desconocidos: {faltantes}")
            for el in f["elementos"]:
                if el["id"] in vista["ids"]:
                    geometria(p, el, vista["tipo"], (ox, oy), k, f["medidas"])
        c.showPage()
    c.save()
    verificar_pdf(destino)


def verificar_pdf(pdf):
    with pymupdf.open(pdf) as doc:
        for pg in doc:
            pg.get_pixmap(matrix=pymupdf.Matrix(0.75, 0.75), alpha=False).save(
                pdf.with_name(f"{pdf.stem}_p{pg.number + 1}.png")
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("proyecto", type=Path)
    a = p.parse_args()
    f = leer(a.proyecto)
    pl = f["plano"]
    emitir(
        a.proyecto,
        f,
        interno(a.proyecto, f"04_plano/{pl['codigo']}_{pl['revision']}.pdf"),
    )
