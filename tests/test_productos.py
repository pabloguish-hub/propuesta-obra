"""Pruebas de archivos y controles con datos sintéticos, sin servicios externos."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image
import pymupdf
from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from calibracion import ejemplo
from comun import CARPETAS, exigir
from imagenes import componer
from lamina import emitir as emitir_lamina
from memoria import calcular, emitir as emitir_memoria
from plano import emitir as emitir_plano
from medir import medir


class Productos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        for d in CARPETAS:
            (self.base / d).mkdir()
        self.f = ejemplo()
        self.f["controles"] = dict.fromkeys(
            ["1", "2", "3", "maquinaria", "4"], "confirmación de fixture"
        )
        self.f["estudios"] = ["Levantamiento pendiente"]
        self.f["lamina"] = dict(
            actual="00_entrada/test.png",
            proyeccion="00_entrada/test.png",
            ubicacion="Caso sintético",
            maquinaria=["Equipo de muestra"],
            secuencia=["Replanteo"],
            controles_riesgo=["Segregar antes de trabajar"],
        )
        self.f["revisiones"] = [dict(rev="A", fecha="2026-01-01", detalle="Fixture")]

    def test_plataforma_y_radier_a_escala(self):
        imagen = "00_entrada/test.png"
        Image.new("RGB", (120, 80), "#859599").save(self.base / imagen)
        pl = self.f["plano"]
        pl["contexto"] = {"mapa": imagen, "pie_mapa": "Sector de prueba"}
        pl["historial"] = [dict(rev="A", fecha="2026-01-01", detalle="Ensayo")]
        pl["hojas"] = []
        for disc, el in [("estructuras", "P1"), ("civil", "R1")]:
            pl["hojas"].append(
                dict(
                    nombre=disc,
                    formato="plataforma_radier",
                    disciplina=disc,
                    elemento=el,
                    escala_planta=10,
                    notas_disciplina=["Huella ficticia."],
                    verificaciones=[["S1", "Verificar"]],
                    partidas=[],
                    fotos_interferencias=[],
                )
            )
        destino = self.base / "04_plano" / "ensayo.pdf"
        emitir_plano(self.base, self.f, destino)
        with pymupdf.open(destino) as pdf:
            self.assertEqual(len(pdf), 2)
            for hoja, rotulo in zip(pdf, ["VISTA ISOMÉTRICA", "CUBICACIÓN GEOMÉTRICA"]):
                self.assertAlmostEqual(hoja.rect.width * 25.4 / 72, 841, places=2)
                self.assertIn(rotulo, hoja.get_text())
                self.assertIn("ESCALA 1:10", hoja.get_text())
                self.assertTrue(
                    any(
                        abs(d["rect"].width * 25.4 / 72 - 300) < 0.01
                        and abs(d["rect"].height * 25.4 / 72 - 200) < 0.01
                        for d in hoja.get_drawings()
                    )
                )
                self.assertTrue(hoja.get_images())
            self.assertIn("6,00 m²", pdf[1].get_text())

    def test_cubicacion_ars5_y_detalles(self):
        from metrado_plataforma import cantidades, editar_cubicacion
        from zipfile import ZipFile
        from xml.etree import ElementTree as ET

        self.f["plano"].update(
            historial=[],
            hojas=[
                dict(
                    formato="detalles_plataforma",
                    disciplina=disc,
                    nombre=disc,
                    bases=[],
                    fuentes=[],
                )
                for disc in ("estructuras", "civil")
            ],
        )
        _, partidas = cantidades(self.f)
        self.assertEqual([p.valor for p in partidas if p.id == "G1"], [6, 198])
        self.assertEqual(
            next(p.valor for p in partidas if p.nombre.startswith("Total vigas")), 14
        )
        out = self.base / "04_plano"
        editar_cubicacion(self.f, out / "metrado.xlsx")
        with ZipFile(out / "metrado.xlsx") as z:
            root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
            ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            valor = root.find(".//s:c[@r='E7']/s:v", ns)
            self.assertEqual(float(valor.text), 198)
            self.assertIn("ISNUMBER", root.find(".//s:c[@r='E27']/s:f", ns).text)
        emitir_plano(self.base, self.f, out / "detalle.pdf")
        with pymupdf.open(out / "detalle.pdf") as pdf:
            self.assertIn("ARS-5", pdf[0].get_text())
            self.assertIn("NCh430:2026", pdf[1].get_text())

    def test_perfiles_independientes(self):
        from comun import exigir_perfiles
        from metrado_plataforma import cantidades

        self.f["perfiles_estructura"] = {"pilares": {"designacion": "Por definir"}}
        with self.assertRaisesRegex(ValueError, "bordes"):
            exigir_perfiles(self.f)
        self.f["perfiles_estructura"]["bordes"] = {
            "designacion": "Perfil de ensayo",
            "kg_m": 20,
        }
        _, partidas = cantidades(self.f)
        self.assertEqual(
            next(p.valor for p in partidas if p.nombre == "Masa de vigas de borde"), 200
        )
        self.assertIsNone(
            next(p.valor for p in partidas if p.nombre == "Masa de pilares")
        )
        self.assertIsNone(
            next(p.valor for p in partidas if p.nombre == "Masa de vigas")
        )

    def test_medida_coplanaria(self):
        cal = dict(
            px=[[10, 10], [200, 20], [160, 170], [20, 150]],
            xy_m=[[0, 0], [3, 0], [3, 2], [0, 2]],
            origen="Patrón",
            coplanar_confirmado=True,
            tolerancia_m=0.001,
        )
        self.assertAlmostEqual(
            medir(cal, {"lado": [[10, 10], [200, 20]]})["lado"]["valor"], 3
        )
        with self.assertRaises(ValueError):
            medir(cal, {"fuera": [[10, 10], [450, 450]]})

    def test_controles_directo(self):
        f = {"modo": "directo", "controles": {}}
        for punto in ["2", "3", "4"]:
            exigir(f, punto)
        for punto in ["1", "maquinaria"]:
            with self.assertRaises(ValueError):
                exigir(f, punto)

    def test_edicion_fuera_de_mascara(self):
        img = np.random.default_rng(8).integers(0, 256, (330, 400, 3), dtype=np.uint8)
        out = self.base / "02_proyeccion"
        orig = Image.fromarray(img)
        orig.save(out / "recorte.png")
        mask = np.zeros(img.shape[:2], dtype=np.uint8)
        mask[110:160, 140:220] = 255
        Image.fromarray(mask).save(out / "mascara.png")
        edit = img.copy()
        edit[mask > 0] = [100, 160, 20]
        Image.fromarray(edit).save(out / "generada.png")
        (out / "recorte.json").write_text(json.dumps([0, 0, 400, 330]))
        componer(self.base, self.f, orig, out)
        result = np.asarray(Image.open(out / "proyeccion.png"))[:330]
        self.assertTrue(np.array_equal(result[mask == 0], img[mask == 0]))
        self.assertFalse(np.array_equal(result[mask > 0], img[mask > 0]))

    def test_memoria_viga(self):
        datos = dict(
            L_m=4,
            tributario_m=2,
            G_kPa=1,
            Q_kPa=2,
            gamma_G=1,
            gamma_Q=1,
            E_GPa=200,
            I_m4=0.0001,
        )
        caso = dict(
            modelo="viga_simple",
            datos={
                k: dict(valor=v, fuente="Prueba algebraica", estado="verificado")
                for k, v in datos.items()
            },
        )
        _, r = calcular(caso)
        self.assertTrue(any("12.000 kN·m" in item for item in r))
        caso["datos"]["L_m"]["estado"] = "pendiente"
        self.assertIn("POR VERIFICAR", calcular(caso)[1][0])

    def test_emision_pdf_pptx_y_memoria(self):
        Image.new("RGB", (240, 320), "#849B9A").save(self.base / "00_entrada/test.png")

        # Los campos de presentación se limitan a las dimensiones principales.
        for m in self.f["medidas"].values():
            m["origen"] = "Patrón"
        # Las fichas anteriores pueden conservar una ruta de control interno.
        self.f["lamina"]["perspectiva"] = "01_analisis/solo_para_revision.png"
        plano = self.base / "04_plano/cal.pdf"
        emitir_plano(self.base, self.f, plano)
        with pymupdf.open(plano) as d:
            self.assertAlmostEqual(d[0].rect.width * 25.4 / 72, 841, places=1)
            self.assertGreater(len(d[0].get_drawings()), 10)
        emitir_memoria(self.base, self.f)
        self.assertTrue((self.base / "04_plano/memoria_criterios.pdf").exists())
        for rev, n in (("A", 1), ("B", 1)):
            if rev == "B":
                self.f["revisiones"].append(
                    dict(
                        rev="B",
                        fecha="2026-01-02",
                        detalle="Plano incorporado",
                        plano="04_plano/cal.pdf",
                    )
                )
            if rev == "B":
                self.f["lamina"]["maquinaria"] = []
                self.f["lamina"]["mostrar_maquinaria"] = False
            emitir_lamina(self.base, self.f, rev)
            pref = self.base / "03_lamina" / ("lamina_Rev_" + rev)
            ppt = Presentation(pref.with_suffix(".pptx"))
            textos = " ".join(
                shape.text for shape in ppt.slides[0].shapes if shape.has_text_frame
            )
            self.assertEqual("Equipos y maquinaria" in textos, rev == "A")
            self.assertEqual(len(ppt.slides), n)
            self.assertAlmostEqual(ppt.slide_width.mm, 420, places=2)
            self.assertAlmostEqual(ppt.slide_height.mm, 297, places=2)
            with pymupdf.open(pref.with_suffix(".pdf")) as doc:
                self.assertEqual(len(doc), n)
                self.assertEqual(
                    "Equipos y maquinaria" in doc[0].get_text(), rev == "A"
                )
                self.assertIn("Propuesta preliminar", doc[0].get_text())
                self.assertAlmostEqual(doc[0].rect.width * 25.4 / 72, 420, places=1)
            with self.assertRaises(ValueError):
                emitir_lamina(self.base, self.f, rev)


if __name__ == "__main__":
    unittest.main()
