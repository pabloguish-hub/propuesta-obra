"""Recorte por ventana y overlay en un CRS proyectado en metros."""

import argparse
import math
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw
from pyproj import CRS, Geod, Transformer
from rasterio.enums import Resampling
from rasterio.windows import Window

from comun import guardar, interno, leer, nota
from imagenes import fuente


def recortar(base, ficha, origen):
    orto = ficha["ortofoto"]
    with rasterio.open(origen) as src:
        crs = CRS.from_user_input(src.crs or orto.get("crs") or ficha.get("crs"))
        if not crs.is_projected or not math.isclose(
            crs.axis_info[0].unit_conversion_factor, 1
        ):
            raise ValueError(
                "El overlay métrico requiere un CRS proyectado en metros. Reproyecte el área de interés."
            )
        if src.transform.is_identity and not orto.get("georreferencia_confirmada"):
            raise ValueError("Falta transformación geográfica o world file asociado.")
        x0, y0, x1, y1 = orto["bbox_m"]
        if x1 <= x0 or y1 <= y0:
            raise ValueError("Extensión inválida")
        puntos = [
            (~src.transform) * (x, y)
            for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1))
        ]
        xs, ys = zip(*puntos)
        x, y = math.floor(min(xs)), math.floor(min(ys))
        win = Window(x, y, math.ceil(max(xs)) - x, math.ceil(max(ys)) - y).intersection(
            Window(0, 0, src.width, src.height)
        )
        factor = max(1, win.width / 3000, win.height / 3000)
        w, h = max(1, round(win.width / factor)), max(1, round(win.height / factor))
        bands = [1, 2, 3] if src.count >= 3 else [1, 1, 1]
        img = src.read(
            bands,
            window=win,
            out_shape=(3, h, w),
            resampling=Resampling.bilinear,
            masked=True,
        )
        arr = np.moveaxis(img.filled(0), 0, 2)
        if arr.dtype != np.uint8:
            low, high = np.percentile(img.compressed(), [1, 99])
            arr = np.clip(
                (arr.astype(float) - low) * 255 / max(high - low, 1), 0, 255
            ).astype(np.uint8)
        tr = src.window_transform(win) * src.transform.scale(
            win.width / w, win.height / h
        )
        orto.update(
            crs=crs.to_string(),
            transform=list(tr)[:6],
            cm_px_origen=[100 * v for v in src.res],
            recorte="00_entrada/ortofoto.tif",
            resolucion_salida_m=[math.hypot(tr.a, tr.d), math.hypot(tr.b, tr.e)],
        )
        with rasterio.open(
            base / orto["recorte"],
            "w",
            driver="GTiff",
            width=w,
            height=h,
            count=3,
            dtype="uint8",
            crs=crs,
            transform=tr,
            compress="deflate",
        ) as out:
            out.write(np.moveaxis(arr, 2, 0))
    guardar(base, ficha)
    nota(
        base,
        "Ortofoto recortada por ventana. CRS, transformación y resolución guardados.",
    )


def overlay(base, ficha):
    orto = ficha["ortofoto"]
    with rasterio.open(interno(base, orto["recorte"])) as ds:
        im = Image.fromarray(np.moveaxis(ds.read(), 0, 2)).convert("RGBA")
        tr, crs = ds.transform, ds.crs

    def px(xy):
        return tuple((~tr) * tuple(xy))

    puntos = orto["poligono_m"]
    if len(puntos) < 3:
        raise ValueError("Defina el contorno en coordenadas del CRS.")
    capa = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(capa)
    xy = [px(p) for p in puntos]
    d.polygon(xy, fill=(17, 125, 115, 75))
    d.line(xy + [xy[0]], fill="#165A55", width=4)
    for i, p in enumerate(puntos):
        q = puntos[(i + 1) % len(puntos)]
        mid = px(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
        d.text(
            mid,
            f"{math.dist(p, q):.2f} m",
            font=fuente(18),
            fill="black",
            stroke_width=2,
            stroke_fill="white",
        )
    geo = Transformer.from_crs(4326, crs, always_xy=True)
    for foto in ficha["fotos"]:
        if foto["exif"].get("gps"):
            x, y = px(geo.transform(*foto["exif"]["gps"]))
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill="red")
            d.text((x + 6, y), foto["id"], font=fuente(18), fill="red")
    ref = (im.width * 0.84, im.height * 0.16)
    mundo = tr * ref
    lon, lat = Transformer.from_crs(crs, 4326, always_xy=True).transform(*mundo)
    lon2, lat2, _ = Geod(ellps="WGS84").fwd(lon, lat, 0, 100)
    nx, ny = px(geo.transform(lon2, lat2))
    dx, dy = nx - ref[0], ny - ref[1]
    distancia = math.hypot(dx, dy)
    punta = (ref[0] + 40 * dx / distancia, ref[1] + 40 * dy / distancia)
    d.line((ref, punta), fill="black", width=4)
    d.text(
        punta, "N", font=fuente(20), fill="black", stroke_width=2, stroke_fill="white"
    )
    metros = orto["barra_m"]
    ancho = metros / math.hypot(tr.a, tr.d)
    if ancho > im.width - 40:
        raise ValueError("Escala gráfica excede el recorte.")
    d.line((20, im.height - 22, 20 + ancho, im.height - 22), fill="black", width=6)
    d.text(
        (20, im.height - 50),
        f"{metros} m · Cotas referenciales",
        font=fuente(18),
        fill="black",
        stroke_width=2,
        stroke_fill="white",
    )
    Image.alpha_composite(im, capa).convert("RGB").save(
        base / "02_proyeccion/overlay.png"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("accion", choices=["recortar", "overlay"])
    p.add_argument("proyecto", type=Path)
    p.add_argument("--origen", type=Path)
    a = p.parse_args()
    f = leer(a.proyecto)
    if a.accion == "recortar":
        recortar(a.proyecto, f, a.origen)
    else:
        overlay(a.proyecto, f)
