import importlib
import shutil
import subprocess
import sys

MODULOS = "pymupdf PIL pillow_heif cv2 numpy rasterio pyproj yaml reportlab pptx tzdata".split()


def salida(*args):
    p = subprocess.run(
        args, capture_output=True, text=True, errors="replace", timeout=30
    )
    return p.returncode, (p.stdout + p.stderr).strip()


def verificar():
    problemas = []
    print("Python", sys.version.split()[0], sys.executable)
    if sys.version_info < (3, 11):
        problemas.append("Instale Python 3.11 o posterior.")
    for nombre in MODULOS:
        try:
            m = importlib.import_module(nombre)
            print(nombre, getattr(m, "__version__", "disponible"))
        except (ImportError, OSError) as error:
            problemas.append(
                f"{nombre}: {error}. Ejecute python -m pip install -r requirements.txt"
            )
    exe = shutil.which("codex")
    if not exe:
        problemas.append("Instale Codex CLI y ejecute codex login.")
    else:
        print(salida(exe, "--version")[1])
        rc, sesion = salida(exe, "login", "status")
        print(sesion)
        if rc or "chatgpt" not in sesion.lower():
            problemas.append("Inicie sesión con ChatGPT mediante codex login.")
        rc, funciones = salida(exe, "features", "list")
        habilitada = any(
            l.split()[:1] == ["image_generation"] and l.split()[-1] == "true"
            for l in funciones.splitlines()
        )
        print("image_generation:", "habilitada" if habilitada else "sin confirmar")
        if rc or not habilitada:
            problemas.append("Revise la versión y configuración de Codex CLI.")
    for mensaje in problemas:
        print(mensaje)
    print("La prueba efectiva de imagen requiere editar un recorte con el generador.")
    return bool(problemas)


if __name__ == "__main__":
    sys.exit(verificar())
