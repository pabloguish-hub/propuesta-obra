"""Composición común de la lámina A3 para PDF directo y PowerPoint editable."""

import argparse
from pathlib import Path
import tempfile

import pymupdf
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Mm, Pt
from reportlab.lib.utils import simpleSplit

from comun import config, exigir, interno, leer, ruta
from plano import verificar_pdf

MM = 72 / 25.4
AZUL = "183744"
VERDE = "096C67"
GRIS = "4A5C63"


class Lamina:
    def __init__(self):
        self.pdf = pymupdf.open()
        self.ppt = Presentation()
        self.ppt.slide_width = Mm(420)
        self.ppt.slide_height = Mm(297)

    def pagina(self):
        self.pg = self.pdf.new_page(width=420 * MM, height=297 * MM)
        self.slide = self.ppt.slides.add_slide(self.ppt.slide_layouts[6])

    def texto(self, x, y, w, txt, pt=12, color=AZUL, negrita=False):
        fuente = "Helvetica-Bold" if negrita else "Helvetica"
        lineas = simpleSplit(str(txt), fuente, pt, w * MM - 3)
        rgb = tuple(int(color[i : i + 2], 16) / 255 for i in (0, 2, 4))
        for linea in lineas:
            self.pg.insert_text(
                (x * MM, y * MM + pt),
                linea,
                fontsize=pt,
                fontname="hebo" if negrita else "helv",
                color=rgb,
            )
            t = self.slide.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Pt(pt * 1.55))
            tf = t.text_frame
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            tf.word_wrap = False
            run = tf.paragraphs[0].add_run()
            run.text = linea
            run.font.name = "Arial"
            run.font.size = Pt(pt)
            run.font.bold = negrita
            run.font.color.rgb = RGBColor.from_string(color)
            y += pt * 1.3 / MM
        return y

    def imagen(self, x, y, w, h, path):
        with Image.open(path) as im:
            factor = min(w / im.width, h / im.height)
            ancho, alto = im.width * factor, im.height * factor
        x += (w - ancho) / 2
        y += (h - alto) / 2
        self.pg.insert_image(
            pymupdf.Rect(x * MM, y * MM, (x + ancho) * MM, (y + alto) * MM),
            filename=str(path),
        )
        self.slide.shapes.add_picture(str(path), Mm(x), Mm(y), Mm(ancho), Mm(alto))

    def cabecera(self, f, rev, sub):
        self.pagina()
        self.texto(
            12,
            8,
            375,
            f["organizacion"] + "   /   " + f["sector"] + "   /   REV " + rev,
            13,
            VERDE,
            True,
        )
        self.texto(12, 18, 391, f["titulo"], 23, AZUL, True)
        self.texto(12, 33, 387, sub, 13, GRIS)
        if config().get("logo"):
            self.imagen(386, 4, 22, 13, ruta(config()["logo"]))
        self.texto(
            12,
            281,
            250,
            "Propuesta preliminar – sujeta a validación de Ingeniería",
            12,
            VERDE,
            True,
        )
        self.texto(
            266,
            281,
            145,
            f["autor"] + " · " + f["cargo"] + " · " + f["fecha"],
            10,
            GRIS,
        )


def emitir(base, f, rev):
    for punto in ("1", "3", "maquinaria"):
        exigir(f, punto)
    datos = f["lamina"]
    r = next(item for item in f["revisiones"] if item["rev"] == rev)
    sufijo = f"lamina_Rev_{rev}"
    carpeta = base / "03_lamina"
    if any((carpeta / (sufijo + ext)).exists() for ext in (".pdf", ".pptx")):
        raise ValueError("La revisión ya existe. Emita una revisión nueva.")
    l = Lamina()
    medidas = [
        f"{k}: {m['valor']} {m['unidad']} · {m['origen']}"
        for k, m in f["medidas"].items()
    ]
    l.cabecera(
        f, rev, "Ampliación propuesta · antecedentes para revisión de Ingeniería"
    )

    def paneles(tmp):
        paneles = [
            ("Situación actual", interno(base, datos["actual"])),
            ("Proyección referencial", interno(base, datos["proyeccion"])),
        ]
        if datos.get("mapa"):
            paneles.append(("Ubicación relativa", interno(base, datos["mapa"])))
        if r.get("plano"):
            exigir(f, "4")
            pl = f["plano"]
            mini = Path(tmp) / "mini.png"
            with pymupdf.open(interno(base, r["plano"])) as doc:
                doc[0].get_pixmap(matrix=pymupdf.Matrix(1.2, 1.2)).save(mini)
            paneles.append((pl["codigo"] + " · Rev " + pl["revision"], mini))
        ancho = 396 / len(paneles)
        for i, (titulo, path) in enumerate(paneles):
            x = 12 + i * ancho
            l.texto(x, 46, ancho - 3, titulo, 13, VERDE, True)
            l.imagen(x, 55, ancho - 4, 72, path)

    with tempfile.TemporaryDirectory(dir=carpeta) as tmp:
        paneles(tmp)

    def columna(x, secciones):
        y = 136
        for titulo, items in secciones:
            y = l.texto(x, y, 94, titulo, 13, VERDE, True) + 1.3
            for item in items:
                y = l.texto(x, y, 93, str(item), 10.5) + 1.3
            y += 2.5
        if y > 271:
            raise ValueError(
                f"Resumir el texto de la columna {secciones[0][0]}: excede el A3."
            )

        return y

    columna(
        12,
        [
            ("Alcance", [f["solucion"]]),
            ("Dimensiones referenciales", medidas),
            ("Ubicación", [datos["ubicacion"]]),
        ],
    )
    ejecucion = [("Secuencia constructiva", datos["secuencia"])]
    if datos.get("mostrar_maquinaria", True) and datos["maquinaria"]:
        ejecucion.insert(0, ("Equipos y maquinaria", datos["maquinaria"]))
    pie = columna(112, ejecucion)
    if datos.get("perspectiva"):
        alto = 270 - pie - 10
        if alto < 32:
            raise ValueError(
                "Resumir la secuencia para que se lea la comprobación de perspectiva."
            )
        l.texto(112, pie, 94, "Puntos de fuga", 13, VERDE, True)
        l.imagen(112, pie + 8, 93, min(alto, 72), interno(base, datos["perspectiva"]))
    columna(
        212,
        [
            ("Estudios e inspecciones", f["estudios"]),
            ("Permisos y riesgos críticos", datos["controles_riesgo"]),
        ],
    )
    historial = [
        a["rev"] + " · " + a["fecha"] + " · " + a["detalle"]
        for a in f["revisiones"][: f["revisiones"].index(r) + 1]
    ]
    columna(
        312,
        [
            ("Verificaciones pendientes", f["pendientes"]),
            ("Cuadro de revisiones", historial),
        ],
    )
    with tempfile.TemporaryDirectory(dir=carpeta) as tmp:
        pref = Path(tmp) / sufijo
        l.pdf.save(pref.with_suffix(".pdf"), deflate=True)
        l.ppt.save(pref.with_suffix(".pptx"))
        for ext in (".pdf", ".pptx"):
            pref.with_suffix(ext).rename(carpeta / (sufijo + ext))
    verificar_pdf(carpeta / (sufijo + ".pdf"))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("proyecto", type=Path)
    p.add_argument("revision")
    a = p.parse_args()
    emitir(a.proyecto, leer(a.proyecto), a.revision)
