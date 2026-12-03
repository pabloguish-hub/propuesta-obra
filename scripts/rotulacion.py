"""Rotulación de plano en unidades PDF. Usa fuentes locales y conserva texto seleccionable."""

import os
from hashlib import sha256
from itertools import groupby
from math import radians, tan
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from comun import ruta


def fuente_local(nombre):
    ubicaciones = [
        ruta(nombre),
        Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / nombre,
        Path.home() / ".local/share/fonts" / nombre,
        Path.home() / "Library/Fonts" / nombre,
    ]
    archivo = next((p for p in ubicaciones if p.is_file()), None)
    if archivo is None:
        raise FileNotFoundError(
            f"Indicar en config.local.yaml la ruta de la fuente de plano '{nombre}' en rotulacion.archivo."
        )
    alias = "Plano" + sha256(str(archivo.resolve()).encode()).hexdigest()[:16]
    if alias not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(alias, str(archivo)))
    return alias


class Rotulacion:
    def __init__(self, estilo):
        self.fuente = (
            fuente_local(estilo["archivo"])
            if estilo.get("archivo")
            else estilo["fuente_pdf"]
        )
        self.glifos = getattr(pdfmetrics.getFont(self.fuente).face, "charToGlyph", None)
        self.simbolos = estilo.get("simbolos", "Helvetica")
        self.factor = estilo["ancho"]
        self.espacio = estilo.get("espacio_adicional_em", 0)
        self.sesgo = tan(radians(estilo["inclinacion_grados"]))
        if self.factor <= 0:
            raise ValueError("El factor de ancho de la rotulación debe ser positivo.")

    def tramos(self, texto):
        for tiene, grupo in groupby(
            str(texto), lambda c: self.glifos is None or ord(c) in self.glifos
        ):
            yield self.fuente if tiene else self.simbolos, "".join(grupo)

    def ancho(self, texto, alto):
        base = sum(
            pdfmetrics.stringWidth(s, font, alto) for font, s in self.tramos(texto)
        )
        return self.factor * (base + str(texto).count(" ") * self.espacio * alto)

    def lineas(self, texto, alto, limite):
        for parrafo in str(texto).splitlines():
            linea = ""
            for palabra in parrafo.split():
                nueva = (linea + " " + palabra).strip()
                if linea and self.ancho(nueva, alto) > limite:
                    yield linea
                    linea = palabra
                else:
                    linea = nueva
            yield linea

    def escribir(self, c, x, y, texto, alto, centrar=False):
        if centrar:
            x -= self.ancho(texto, alto) / 2
        c.saveState()
        c.transform(self.factor, 0, self.sesgo, 1, x, y)
        out = c.beginText()
        out.setWordSpace(self.espacio * alto)
        for fuente, parte in self.tramos(texto):
            out.setFont(fuente, alto)
            out.textOut(parte)
        c.drawText(out)
        c.restoreState()
