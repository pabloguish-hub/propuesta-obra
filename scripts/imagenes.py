"""Análisis, preparación del recorte y composición PNG sin pérdida."""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from comun import config, exigir, interno, leer, nota

AVISO = "Proyección referencial generada con IA – sujeta a validación de Ingeniería"


def fuente(tamano):
    for familia in ("DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(familia, tamano)
        except OSError:
            pass
    return ImageFont.load_default(size=tamano)


def puntos(datos):
    return [tuple(p) for p in datos]


def analizar(base, ficha, foto, im):
    out = base / "01_analisis"
    dibujo = im.convert("RGBA")
    capa = Image.new("RGBA", im.size)
    trazo = ImageDraw.Draw(capa)
    for item in foto["marcas"]:
        pol = puntos(item["poligono"])
        color = item.get("color", "#167F79")
        trazo.polygon(pol, fill=color + "36")
        trazo.line(pol + [pol[0]], fill=color, width=5)
        x, y = item.get("etiqueta", pol[0])
        trazo.rounded_rectangle((x, y, x + 80, y + 38), 7, fill=color)
        trazo.text((x + 8, y + 3), item["id"], font=fuente(24), fill="white")
        xs, ys = zip(*pol)
        clip = (
            max(0, min(xs) - 60),
            max(0, min(ys) - 60),
            min(im.width, max(xs) + 60),
            min(im.height, max(ys) + 60),
        )
        im.crop(clip).save(out / f"{foto['id']}_{item['id']}_detalle.png")
    leyenda = [f"{m['id']}   {m['nombre']}" for m in foto["marcas"]]
    ancho = im.width
    lienzo = Image.new("RGB", (ancho, im.height + 60 + 46 * len(leyenda)), "#16303B")
    lienzo.paste(Image.alpha_composite(dibujo, capa).convert("RGB"))
    d = ImageDraw.Draw(lienzo)
    d.text(
        (24, im.height + 10),
        "ANÁLISIS DE TERRENO   /   " + foto["id"],
        font=fuente(24),
        fill="#BBDCDD",
    )
    for i, linea in enumerate(leyenda):
        d.text((24, im.height + 55 + 46 * i), linea, font=fuente(25), fill="white")
    lienzo.save(out / f"{foto['id']}_anotada.png")
    lineas = ["# " + ficha["titulo"], ficha["pedido"]]
    for clave, valor in ficha["analisis"].items():
        lineas.extend(["## " + clave, valor])
    lineas.append("## Medidas referenciales")
    for clave, m in ficha["medidas"].items():
        lineas.append(
            f"- {clave}: {m['valor']} {m['unidad']} · {m['origen']} · verificar en terreno"
        )
    (out / "analisis.md").write_text("\n\n".join(lineas) + "\n", "utf-8")


def preparar(base, ficha, foto, im, out):
    exigir(ficha, "1")
    cfg = config()["imagen"]
    mascara = Image.new("L", im.size)
    for pol in foto["mascara"]:
        ImageDraw.Draw(mascara).polygon(puntos(pol), fill=255)
    bbox = mascara.getbbox()
    if bbox is None:
        raise ValueError("Máscara vacía")
    m = cfg["margen_px"]
    box = (
        max(0, bbox[0] - m),
        max(0, bbox[1] - m),
        min(im.width, bbox[2] + m),
        min(im.height, bbox[3] + m),
    )
    im.crop(box).save(out / "recorte.png")
    mascara.crop(box).save(out / "mascara.png")
    guia = im.copy()
    for pol in foto["guia"]:
        xy = puntos(pol)
        ImageDraw.Draw(guia).line(xy + [xy[0]], fill="#00DDB7", width=4)
    guia.crop(box).save(out / "guia.png")
    (out / "recorte.json").write_text(json.dumps(box), "utf-8")
    medidas = ", ".join(
        f"{k} {v['valor']} {v['unidad']} ({v['origen']})"
        for k, v in ficha["medidas"].items()
    )
    texto = (
        f"Edita la fotografía real recorte.png. {ficha['pedido']} {ficha['solucion']} "
        f"Medidas referenciales: {medidas}. Luz: {ficha['analisis'].get('Iluminación', 'igual a la foto')}. "
        f"Calidad: {cfg['calidad']}. Usa guia.png como guía de perspectiva y mascara.png como límite. "
        "Conserva cámara, encuadre, materiales, terminaciones, sombras y objetos existentes. "
        "Sin letras ni logos inventados. Devuelve solo la foto editada."
    )
    (out / "prompt.txt").write_text(texto, "utf-8")


def generar_cli(base, ficha, foto, out):
    exigir(ficha, "1")
    exigir(ficha, "2")
    destino = (out / "generada.png").resolve()
    if destino.exists():
        raise ValueError(
            "Elija otra alternativa o revisión para conservar la imagen anterior."
        )
    instruccion = (
        (out / "prompt.txt").read_text("utf-8")
        + "\nInvoca solo la herramienta integrada de edición de imágenes con las imágenes adjuntas. "
        "Termina inmediatamente al generar una imagen. El proceso Python llamador recupera el PNG. "
        "No uses shell, apps, control de Windows, visores ni herramientas para copiar o editar archivos."
    )
    cmd = [
        config()["imagen"]["codex"],
        "exec",
        "--json",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "-C",
        str(base.resolve()),
    ]
    for archivo in [out / "recorte.png", out / "guia.png", out / "mascara.png"]:
        cmd.extend(["-i", str(archivo.resolve())])
    if foto.get("referencia_aprobada"):
        cmd.extend(["-i", str(interno(base, foto["referencia_aprobada"]))])
        instruccion += " La última imagen es la vista aprobada de referencia."
    proc = subprocess.run(
        cmd + ["--", instruccion],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode:
        raise RuntimeError("Codex no completó la edición: " + proc.stderr[-1500:])
    eventos = []
    for linea in proc.stdout.splitlines():
        try:
            eventos.append(json.loads(linea))
        except ValueError:
            continue
    hilo = next(
        (e.get("thread_id") for e in eventos if e.get("type") == "thread.started"), None
    )
    if not hilo or not re.fullmatch(r"[0-9a-fA-F-]{36}", hilo):
        raise RuntimeError("Codex no identificó el chat de esta generación.")
    raiz = (
        Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "generated_images"
    )
    carpeta = interno(raiz, hilo)
    archivos = list(carpeta.glob("*.png"))
    if len(archivos) != 1:
        raise RuntimeError(
            f"Se esperaba un PNG de la herramienta de imágenes en {carpeta}; se encontraron {len(archivos)}."
        )
    origen = interno(carpeta, archivos[0].name)
    with Image.open(origen) as prueba:
        prueba.verify()
    with origen.open("rb") as src, destino.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    nota(base, "Imagen recibida de la herramienta integrada mediante codex exec.")


def componer(base, ficha, im, out):
    exigir(ficha, "1")
    exigir(ficha, "2")
    cfg = config()["imagen"]
    ref = np.asarray(Image.open(out / "recorte.png").convert("RGB"))
    mask = np.asarray(Image.open(out / "mascara.png").convert("L"))
    alto, ancho = mask.shape
    edit = np.array(
        Image.open(out / "generada.png")
        .convert("RGB")
        .resize((ancho, alto), Image.Resampling.LANCZOS)
    )
    fijo = cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY)
    movil = cv2.cvtColor(edit, cv2.COLOR_RGB2GRAY)
    exterior = (mask == 0).astype("uint8") * 255
    matriz = np.eye(2, 3, dtype="float32")
    score, matriz = cv2.findTransformECC(
        fijo,
        movil,
        matriz,
        cv2.MOTION_EUCLIDEAN,
        (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 150, 1e-6),
        exterior,
    )
    limites = np.array([ancho, alto]) * cfg["desplazamiento_max_fraccion"]
    if score < cfg["correlacion_minima"] or np.any(np.abs(matriz[:, 2]) > limites):
        raise ValueError("Alineación insuficiente. Regenerar el recorte.")
    edit = cv2.warpAffine(
        edit,
        matriz,
        (ancho, alto),
        flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
        borderMode=cv2.BORDER_REPLICATE,
    )
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    alfa = np.clip(dist / max(1, cfg["difuminado_px"]), 0, 1)[:, :, None]
    mezcla = np.rint(ref * (1 - alfa) + edit * alfa).astype("uint8")
    box = tuple(json.loads((out / "recorte.json").read_text()))
    ensamble = im.copy()
    ensamble.paste(Image.fromarray(mezcla), box[:2])
    completo = Image.new("L", im.size)
    completo.paste(Image.fromarray(mask), box[:2])
    fuera = np.asarray(completo) == 0
    if not np.array_equal(np.asarray(im)[fuera], np.asarray(ensamble)[fuera]):
        raise ValueError("Cambios de píxeles fuera de la máscara.")
    # El rótulo ocupa una franja exterior al dominio fotográfico verificado.
    rotulada = Image.new("RGB", (im.width, im.height + 70), "#162F3C")
    rotulada.paste(ensamble)
    ImageDraw.Draw(rotulada).text(
        (10, im.height + 18),
        AVISO,
        font=fuente(max(10, min(28, im.width // 43))),
        fill="white",
    )
    rotulada.save(out / "proyeccion.png")
    detalle = ensamble.crop(box)
    ancho_rotulo = max(detalle.width, 440)
    zoom = Image.new("RGB", (ancho_rotulo, detalle.height + 42), "#162F3C")
    zoom.paste(detalle, ((ancho_rotulo - detalle.width) // 2, 0))
    tipografia = fuente(max(10, min(24, ancho_rotulo // 47)))
    ImageDraw.Draw(zoom).text(
        (6, detalle.height + 12), AVISO, font=tipografia, fill="white"
    )
    zoom.save(out / "proyeccion_detalle.png")
    par = Image.new("RGB", (im.width * 2, rotulada.height), "#162F3C")
    par.paste(im)
    par.paste(rotulada, (im.width, 0))
    ImageDraw.Draw(par).text(
        (10, im.height + 18), "Situación actual", font=fuente(24), fill="white"
    )
    par.save(out / "antes_despues.png")
    nota(
        base,
        f"Composición {out.name}: ECC {score:.4f}; 0 píxeles distintos fuera de la máscara.",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "accion", choices=["analizar", "preparar", "generar-cli", "componer"]
    )
    p.add_argument("proyecto", type=Path)
    p.add_argument("foto")
    p.add_argument("--alternativa", type=int, choices=range(1, 4), default=1)
    a = p.parse_args()
    f = leer(a.proyecto)
    foto = next(v for v in f["fotos"] if v["id"] == a.foto)
    im = Image.open(interno(a.proyecto, foto["vista"])).convert("RGB")
    if a.accion == "analizar":
        analizar(a.proyecto, f, foto, im)
    else:
        out = interno(a.proyecto, f"02_proyeccion/{foto['id']}_alt{a.alternativa}")
        out.mkdir(exist_ok=True)
        if a.accion == "preparar":
            preparar(a.proyecto, f, foto, im, out)
        elif a.accion == "generar-cli":
            generar_cli(a.proyecto, f, foto, out)
        else:
            componer(a.proyecto, f, im, out)
