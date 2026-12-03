import argparse
import tempfile
import re
import shutil
from pathlib import Path

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

from comun import (
    CARPETAS,
    config,
    exigir,
    exigir_perfiles,
    fecha,
    guardar,
    leer,
    nota,
    ruta,
)

register_heif_opener()


def crear(args):
    cfg = config()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.nombre):
        raise ValueError("Use un nombre corto en minúsculas con guiones.")
    base = ruta(cfg["trabajo"]) / "propuestas" / (fecha()[:10] + "_" + args.nombre)
    fotos = [Path(f).resolve(strict=True) for f in args.fotos]
    base.mkdir(parents=True)
    for carpeta in CARPETAS:
        (base / carpeta).mkdir()
    (base / "00_entrada/pedido.txt").write_text(args.pedido, "utf-8")
    ficha = dict(
        version=1,
        titulo=args.titulo,
        pedido=args.pedido,
        fecha=fecha()[:10],
        autor=cfg["autor"],
        cargo=cfg["cargo"],
        organizacion=cfg["organizacion"],
        sector="Por confirmar",
        crs=cfg.get("crs_faena"),
        modo="completo",
        controles={},
        fotos=[],
        medidas={},
        analisis={},
        elementos=[],
        revisiones=[],
    )
    for idx, origen in enumerate(fotos, 1):
        ident = f"F{idx:02d}"
        dest = base / "00_entrada" / (ident + origen.suffix.lower())
        shutil.copyfile(origen, dest)
        with Image.open(dest) as im:
            exif = im.getexif()
            gps = exif.get_ifd(34853)

            def coord(key, hemi):
                grados, minutos, segundos = map(float, gps[key])
                signo = -1 if str(gps[hemi]).strip("b'") in ("S", "W") else 1
                return signo * (grados + minutos / 60 + segundos / 3600)

            datos = dict(
                fecha=str(exif.get_ifd(34665).get(36867, exif.get(306, ""))),
                orientacion=exif.get(274, 1),
                focal_mm=str(exif.get_ifd(34665).get(37386, "")),
                direccion=float(gps[17]) if 17 in gps else None,
                gps=[coord(4, 3), coord(2, 1)] if {1, 2, 3, 4} <= gps.keys() else None,
            )
            vista = ImageOps.exif_transpose(im).convert("RGB")
            rel = "01_analisis/" + ident + "_orientada.png"
            vista.save(base / rel)
            ficha["fotos"].append(
                dict(
                    id=ident,
                    original=dest.relative_to(base).as_posix(),
                    vista=rel,
                    px=list(vista.size),
                    exif=datos,
                    marcas=[],
                )
            )
    guardar(base, ficha)
    nota(base, "Recepción de antecedentes y copia de originales.")
    print(base)


def confirmar(args):
    base = Path(args.proyecto)
    ficha = leer(base)
    for previo in {
        "1": [],
        "2": ["1"],
        "3": ["1", "2"],
        "maquinaria": ["1", "3"],
        "4": ["1", "maquinaria"],
    }[args.punto]:
        exigir(ficha, previo)
    if args.punto in ("1", "4"):
        exigir_perfiles(ficha)
    ficha["controles"][args.punto] = dict(fecha=fecha(), respuesta=args.respuesta)
    guardar(base, ficha)
    nota(base, f"Control {args.punto} · {args.respuesta}")


def perfiles(args):
    ficha = leer(args.proyecto)
    campos = ficha.setdefault("perfiles_estructura", {})
    for rol in ("pilares", "bordes"):
        designacion = getattr(args, rol).strip()
        if not designacion:
            raise ValueError("La designación debe contener la respuesta del usuario.")
        # Un cambio de perfil invalida sus propiedades de catálogo.
        if campos.get(rol, {}).get("designacion") != designacion:
            campos[rol] = {
                "designacion": designacion,
                "origen": "Indicación del usuario",
            }
    guardar(args.proyecto, ficha)
    nota(
        args.proyecto,
        f"Perfiles indicados por el usuario. Pilares {args.pilares}. Bordes {args.bordes}.",
    )


def revisar(args):
    """Guardar instantánea antes de modificar una ficha entre emisiones."""
    base = args.proyecto.resolve()
    ficha = leer(base)
    directorio = base / "revisiones"
    directorio.mkdir(exist_ok=True)
    destino = Path(tempfile.mkdtemp(prefix=fecha()[:10] + "_", dir=directorio))
    for nombre in (
        "proyecto.json",
        "bitacora.md",
        "01_analisis",
        "02_proyeccion",
        "03_lamina",
        "04_plano",
    ):
        fuente = base / nombre
        if fuente.is_dir():
            shutil.copytree(fuente, destino / nombre)
        elif fuente.is_file():
            shutil.copy2(fuente, destino / nombre)
    orden = ["1", "2", "3", "maquinaria", "4"]
    for punto in orden[orden.index(args.desde) :]:
        ficha["controles"].pop(punto, None)
    ficha["revision_en_curso"] = {
        "motivo": args.motivo,
        "desde_control": args.desde,
        "copia": destino.relative_to(base).as_posix(),
    }
    guardar(base, ficha)
    nota(
        base,
        f"Nueva revisión: {args.motivo}. Instantánea conservada en {destino.name}.",
    )
    print(destino)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    sub = cli.add_subparsers(required=True)
    p = sub.add_parser("crear")
    for campo in ("nombre", "titulo", "pedido"):
        p.add_argument("--" + campo, required=True)
    p.add_argument("--fotos", nargs="*", default=[])
    p.set_defaults(run=crear)
    p = sub.add_parser("confirmar")
    p.add_argument("proyecto")
    p.add_argument("punto", choices=["1", "2", "3", "4", "maquinaria"])
    p.add_argument("respuesta")
    p.set_defaults(run=confirmar)
    p = sub.add_parser("perfiles")
    p.add_argument("proyecto", type=Path)
    p.add_argument("--pilares", required=True)
    p.add_argument("--bordes", required=True)
    p.set_defaults(run=perfiles)
    p = sub.add_parser("revisar")
    p.add_argument("proyecto", type=Path)
    p.add_argument("--desde", required=True, choices=["1", "2", "3", "maquinaria", "4"])
    p.add_argument("--motivo", required=True)
    p.set_defaults(run=revisar)
    a = cli.parse_args()
    a.run(a)
