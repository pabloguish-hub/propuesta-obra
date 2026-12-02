"""Medición coplanaria de segmentos. XY de control y resultados en metros."""

import argparse
from pathlib import Path
import cv2
import numpy as np
from comun import guardar, leer, nota


def medir(calibracion, tramos):
    px = np.asarray(calibracion["px"], dtype="float64").reshape(-1, 2)
    xy = np.asarray(calibracion["xy_m"], dtype="float64").reshape(-1, 2)
    if (
        px.shape != xy.shape
        or len(px) < 4
        or not np.isfinite(px).all()
        or not np.isfinite(xy).all()
    ):
        raise ValueError(
            "Se requieren al menos cuatro pares píxel/XY coplanarios y finitos."
        )
    if not calibracion.get("origen") or not calibracion.get("coplanar_confirmado"):
        raise ValueError("Confirmar coplanaridad y origen de los controles.")
    H, _ = cv2.findHomography(px, xy, method=0)
    if H is None or not np.isfinite(H).all() or np.linalg.matrix_rank(H) != 3:
        raise ValueError("Controles degenerados; elegir puntos no colineales.")

    def transformar(puntos):
        return cv2.perspectiveTransform(
            np.asarray(puntos, dtype="float64").reshape(1, -1, 2), H
        )[0]

    residuo = np.linalg.norm(transformar(px) - xy, axis=1).max()
    if residuo > calibracion["tolerancia_m"]:
        raise ValueError(f"Residuo máximo {residuo:.4f} m supera tolerancia declarada.")
    dominio = cv2.convexHull(px.astype("float32"))
    resultado = {}
    for clave, segmento in tramos.items():
        if len(segmento) != 2 or not all(
            cv2.pointPolygonTest(dominio, tuple(map(float, p)), False) >= 0
            for p in segmento
        ):
            raise ValueError("Los extremos deben quedar dentro de la zona calibrada.")
        a, b = transformar(segmento)
        resultado[clave] = dict(
            valor=round(float(np.linalg.norm(a - b)), 4),
            unidad="m",
            origen=calibracion["origen"]
            + " · homografía coplanaria; verificar en terreno",
            residuo_max_m=float(residuo),
        )
    return resultado


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("proyecto", type=Path)
    p.add_argument("foto")
    a = p.parse_args()
    f = leer(a.proyecto)
    if f["controles"].get("1"):
        p.error(
            "Abra una revisión desde el control 1 para cambiar medidas ya aprobadas."
        )
    foto = next(v for v in f["fotos"] if v["id"] == a.foto)
    resultado = medir(foto["calibracion_plano"], foto["tramos_px"])
    f["medidas"].update(resultado)
    guardar(a.proyecto, f)
    nota(
        a.proyecto,
        "Medición referencial coplanaria en " + a.foto + ": " + ", ".join(resultado),
    )
