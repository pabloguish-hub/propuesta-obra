import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from perspectiva import estimar_fuga, restituir


class Perspectiva(unittest.TestCase):
    def test_fugas_fuera_de_la_foto_y_plataforma_bajo_vista(self):
        def segmentos(vp):
            fuga = np.array(vp)
            resultado = []
            for p in [(110, 70), (340, 160), (200, 425)]:
                punto = np.array(p)
                otro = punto + 0.24 * (fuga - punto)
                resultado.append([*punto, *otro])
            return resultado

        cfg = dict(
            aristas=dict(
                profundidad=segmentos((-300, 480)), frente=segmentos((1050, 480))
            ),
            medidas_en_planta=["largo", "ancho"],
            arranque_px=[120, 260],
            extremo_empalme_x_px=230,
            signo_frente=1,
            signo_profundidad=-1,
            base_arranque_y_px=380,
            pasamano_arranque_y_px=220,
        )
        medidas = {
            k: dict(unidad="m", valor=v) for k, v in zip(["largo", "ancho"], [3, 2])
        }
        m = restituir(cfg, medidas, (640, 720))
        for k, real in [("profundidad", [-300, 480]), ("frente", [1050, 480])]:
            np.testing.assert_allclose(m["fugas_px"][k], real, atol=1e-7)
        self.assertLess(m["piso"][3][1], m["piso"][0][1])
        for nivel in ("radier", "piso", "baranda"):
            for i, j, k in [
                (0, 3, "profundidad"),
                (1, 2, "profundidad"),
                (0, 1, "frente"),
                (3, 2, "frente"),
            ]:
                a, b = np.array(m[nivel])[[i, j]]
                vp = np.array(m["fugas_px"][k])
                recta = b - a
                dist = abs(np.linalg.det(np.stack((recta, vp - a)))) / np.linalg.norm(
                    vp - a
                )
                self.assertLess(dist, 0.003)

    def test_paralelas_en_imagen(self):
        with self.assertRaisesRegex(ValueError, "paralela"):
            estimar_fuga([[0, 5, 20, 5], [0, 13, 20, 13]])
