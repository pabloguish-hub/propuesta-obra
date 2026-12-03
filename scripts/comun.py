from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parents[1]
CARPETAS = ("00_entrada", "01_analisis", "02_proyeccion", "03_lamina", "04_plano")


def config():
    datos = yaml.safe_load((SKILL / "config.yaml").read_text("utf-8"))
    local = SKILL / "config.local.yaml"
    if local.exists():
        for clave, valor in yaml.safe_load(local.read_text("utf-8")).items():
            if isinstance(valor, dict) and isinstance(datos.get(clave), dict):
                datos[clave].update(valor)
            else:
                datos[clave] = valor
    return datos


def fecha():
    from zoneinfo import ZoneInfo

    return datetime.now(ZoneInfo(config()["zona_horaria"])).isoformat(
        timespec="seconds"
    )


def ruta(valor):
    return (SKILL / Path(valor).expanduser()).resolve()


def interno(base, valor):
    destino = (base / valor).resolve()
    if not destino.is_relative_to(base.resolve()):
        raise ValueError("Ruta fuera de la propuesta")
    return destino


def guardar(base, ficha):
    destino = base / "proyecto.json"
    fd, nombre = tempfile.mkstemp(dir=base, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(ficha, out, indent=2, ensure_ascii=False, allow_nan=False)
            out.write("\n")
        os.replace(nombre, destino)
    finally:
        Path(nombre).unlink(missing_ok=True)


def leer(base):
    return json.loads((base / "proyecto.json").read_text("utf-8"))


def nota(base, mensaje):
    with (base / "bitacora.md").open("a", encoding="utf-8") as out:
        out.write(f"- {fecha()} · {mensaje}\n")


def exigir(ficha, punto):
    if ficha.get("modo") == "directo" and punto in ("2", "3", "4"):
        return
    if not ficha.get("controles", {}).get(punto):
        raise ValueError(f"Se requiere confirmación del usuario en el control {punto}.")


def exigir_perfiles(ficha):
    elementos = ficha.get("elementos", [])
    if any(el.get("tipo") == "plataforma" for el in elementos) or ficha.get(
        "perfiles_estructura"
    ):
        perfiles = ficha.get("perfiles_estructura", {})
        faltan = [
            rol
            for rol in ("pilares", "bordes")
            if not perfiles.get(rol, {}).get("designacion", "").strip()
        ]
        if faltan:
            raise ValueError(
                "Preguntar al usuario por los perfiles de "
                + ", ".join(faltan)
                + ". Registrar su respuesta, incluso si quedan por definir."
            )
