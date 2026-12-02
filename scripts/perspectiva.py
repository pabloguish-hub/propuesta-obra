"""Restituir una guía de plataforma desde dos familias ortogonales de aristas."""

import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from comun import guardar, interno, leer
from imagenes import fuente


def estimar_fuga(segmentos):
    aristas = np.asarray(segmentos, dtype=float).reshape(-1, 2, 2)
    if len(aristas) < 2 or not np.isfinite(aristas).all():
        raise ValueError("Se necesitan al menos dos aristas finitas por familia.")
    hom = np.concatenate([aristas, np.ones((*aristas.shape[:2], 1))], axis=2)
    rectas = np.cross(hom[:, 0], hom[:, 1])
    norma = np.linalg.norm(rectas[:, :2], axis=1)
    if np.any(norma == 0):
        raise ValueError("Arista de longitud nula.")
    rectas /= norma[:, None]
    if np.linalg.cond(rectas[:, :2]) > 1000:
        raise ValueError(
            "Familia casi paralela en imagen. Buscar otras aristas o tratar el punto como infinito."
        )
    fuga = np.linalg.lstsq(rectas[:, :2], -rectas[:, 2], rcond=None)[0]
    dist = np.linalg.norm(fuga - aristas.mean(axis=1), axis=1)
    residuos = abs(rectas @ np.r_[fuga, 1]) / np.maximum(dist, 1e-12)
    errores = np.degrees(np.arcsin(np.clip(residuos, 0, 1)))
    return fuga, errores


def restituir(config, medidas, tam):
    familias = config["aristas"]
    resultados = {k: estimar_fuga(lineas) for k, lineas in familias.items()}
    a, b = [resultados[k][0] for k in ("profundidad", "frente")]
    c = np.array(config.get("principal_px", np.array(tam) / 2), dtype=float)
    focal2 = -np.dot(a - c, b - c)
    if focal2 <= 0:
        raise ValueError(
            "Fugas incompatibles con ejes ortogonales y el punto principal indicado."
        )
    focal = math.sqrt(focal2)

    def direccion(p):
        r = np.r_[p - c, focal]
        return r / np.linalg.norm(r)

    largo, ancho = (medidas[k] for k in config["medidas_en_planta"])
    if any(m["unidad"] != "m" or m["valor"] <= 0 for m in (largo, ancho)):
        raise ValueError("Se requieren dimensiones positivas en metros.")
    s = np.array(config["arranque_px"], dtype=float)
    extremo_x = config["extremo_empalme_x_px"]
    if config["signo_frente"] not in (-1, 1) or config["signo_profundidad"] not in (
        -1,
        1,
    ):
        raise ValueError("Los signos deben ser +1 o -1.")
    u = direccion(b) * config["signo_frente"]
    v = direccion(a) * config["signo_profundidad"]
    z = np.cross(u, v)
    if z[1] > 0:
        z = -z
    z /= np.linalg.norm(z)

    def proyectar(p):
        if p[2] <= 0:
            raise ValueError("Vértice detrás de la cámara.")
        return c + focal * p[:2] / p[2]

    if extremo_x == s[0]:
        raise ValueError(
            "La referencia de empalme requiere extensión horizontal en la imagen."
        )
    profundidad = largo["valor"] * u[2] * (b[0] - extremo_x) / (extremo_x - s[0])
    origen = np.r_[s - c, focal] * profundidad / focal
    esquina = np.array(
        [
            origen,
            origen + u * largo["valor"],
            origen + u * largo["valor"] + v * ancho["valor"],
            origen + v * ancho["valor"],
        ]
    )

    def nivel(y):
        # Altura visual según un punto vertical del arranque. No es una cota levantada.
        h = ((y - c[1]) * origen[2] - focal * origen[1]) / (
            focal * z[1] - (y - c[1]) * z[2]
        )
        return [proyectar(q + h * z).round(3).tolist() for q in esquina]

    return {
        "fugas_px": {k: p.tolist() for k, (p, _) in resultados.items()},
        "residuos_angulares_grados": {
            k: e.tolist() for k, (_, e) in resultados.items()
        },
        "piso": [proyectar(q).round(3).tolist() for q in esquina],
        "radier": nivel(config["base_arranque_y_px"]),
        "baranda": nivel(config["pasamano_arranque_y_px"]),
    }


COLORES = {"profundidad": "#007FD0", "frente": "#D75313"}


def dibujar_fugas(im, config, modelo, destino, con_guia=False):
    puntos = modelo["fugas_px"]
    w, h = im.size
    xmin = min(0, *[p[0] for p in puntos.values()]) - 90
    xmax = max(w, *[p[0] for p in puntos.values()]) + 90
    ymin = min(0, *[p[1] for p in puntos.values()]) - 20
    ymax = max(h, *[p[1] for p in puntos.values()]) + 20
    escala = min(1700 / (xmax - xmin), 1080 / (ymax - ymin))
    alto = round((ymax - ymin) * escala) + 150
    lienzo = Image.new("RGB", (round((xmax - xmin) * escala), alto), "#EEF1F0")

    def xy(p):
        return (round((p[0] - xmin) * escala), round((p[1] - ymin) * escala) + 66)

    lienzo.paste(
        im.resize((round(w * escala), round(h * escala)), Image.Resampling.LANCZOS),
        xy((0, 0)),
    )
    d = ImageDraw.Draw(lienzo)
    d.text(
        (24, 13),
        "F01  /  Restitución de la perspectiva de cámara",
        font=fuente(29),
        fill="#19343E",
    )
    for key, segments in config["aristas"].items():
        color = COLORES[key]
        vp = np.array(puntos[key])
        for x0, y0, x1, y1 in segments:
            pts = np.array([[x0, y0], [x1, y1]])
            cerca = pts[np.argmin(np.linalg.norm(pts - vp, axis=1))]
            d.line([xy(vp), xy(cerca)], fill=color, width=1)
            d.line([xy(pts[0]), xy(pts[1])], fill="white", width=6)
            d.line([xy(pts[0]), xy(pts[1])], fill=color, width=3)
        x, y = xy(vp)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=color, outline="white", width=2)
        rotulo = "PF1 · profundidad" if key == "profundidad" else "PF2 · frente"
        delta = (
            9 if key == "profundidad" else -d.textlength(rotulo, font=fuente(20)) - 10
        )
        d.text(
            (x + delta, y + 10),
            rotulo,
            font=fuente(20),
            fill=color,
            stroke_width=2,
            stroke_fill="white",
        )
    l, r = (xy(puntos[k]) for k in ("profundidad", "frente"))
    for t in np.arange(0, 1, 0.012):
        par = [
            tuple((1 - q) * np.array(l) + q * np.array(r))
            for q in (t, min(1, t + 0.006))
        ]
        d.line(par, fill="#2D5358", width=2)
    if con_guia:
        for vertices in [modelo["radier"], modelo["piso"], modelo["baranda"]]:
            for i, j, k in (
                (0, 1, "frente"),
                (3, 2, "frente"),
                (0, 3, "profundidad"),
                (1, 2, "profundidad"),
            ):
                u, v = xy(vertices[i]), xy(vertices[j])
                d.line([u, v], fill="white", width=5)
                d.line([u, v], fill=COLORES[k], width=3)
        for i in range(4):
            d.line(
                [xy(modelo["baranda"][i]), xy(modelo["radier"][i])],
                fill="#148D72",
                width=2,
            )
        for k in ("profundidad", "frente"):
            v1, v2 = (
                np.array(xy(modelo["piso"][0])),
                np.array(xy(modelo["fugas_px"][k])),
            )
            largo = np.linalg.norm(v2 - v1)
            for t in np.arange(0, largo, 11):
                d.line(
                    [tuple(v1 + (v2 - v1) * q / largo) for q in (t, min(largo, t + 6))],
                    fill=COLORES[k],
                    width=2,
                )
    d.text(
        (24, alto - 71),
        "Trazo grueso: arista observada     ·     Trazo fino: prolongación     ·     Línea discontinua: horizonte estimado",
        font=fuente(20),
        fill="#243F49",
    )
    d.text(
        (24, alto - 38),
        "Los dos puntos se muestran fuera del encuadre original. Se omiten las diagonales de arriostramiento.",
        font=fuente(18),
        fill="#41575D",
    )
    lienzo.save(destino)


def caras(modelo):
    piso, base, rail = (modelo[k] for k in ("piso", "radier", "baranda"))
    return (
        [piso, base]
        + [[piso[i], piso[j], rail[j], rail[i]] for i, j in [(0, 3), (3, 2), (2, 1)]]
        + [[piso[i], base[i]] for i in range(4)]
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("proyecto", type=Path)
    p.add_argument("foto")
    args = p.parse_args()
    f = leer(args.proyecto)
    foto = next(v for v in f["fotos"] if v["id"] == args.foto)
    cfg = foto["perspectiva"]
    im = Image.open(interno(args.proyecto, foto["vista"])).convert("RGB")
    modelo = restituir(cfg, f["medidas"], im.size)
    dibujar_fugas(
        im,
        cfg,
        modelo,
        args.proyecto / "01_analisis" / (args.foto + "_puntos_fuga.png"),
    )
    dibujar_fugas(
        im,
        cfg,
        modelo,
        args.proyecto / "01_analisis" / (args.foto + "_guia_fugas.png"),
        con_guia=True,
    )
    foto["restitucion"] = modelo
    foto["guia"] = [np.rint(poly).astype(int).tolist() for poly in caras(modelo)]
    guardar(args.proyecto, f)
