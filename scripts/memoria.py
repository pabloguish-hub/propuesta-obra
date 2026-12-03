import argparse
import math
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

from comun import exigir, leer
from plano import verificar_pdf


def calcular(caso):
    """Los parámetros entran en las unidades declaradas; no se suponen coeficientes."""
    tipo = caso["modelo"]
    modelos = {
        "viga_simple": (
            [
                "L_m",
                "tributario_m",
                "G_kPa",
                "Q_kPa",
                "gamma_G",
                "gamma_Q",
                "E_GPa",
                "I_m4",
            ],
            "Viga simplemente apoyada con carga uniforme. Cortante y momento mayorados; flecha de servicio sin mayorar.",
        ),
        "zapata_centrada": (
            ["N_serv_kN", "B_m", "L_m"],
            "Contacto uniforme, resultante centrada y apoyo en compresión.",
        ),
        "presion_lateral": (
            ["presion_kPa", "area_m2", "brazo_m"],
            "Presión uniforme de diseño aportada por Ingeniería.",
        ),
        "corte_basal": (
            ["coeficiente", "peso_sismico_kN"],
            "Estimación estática; el coeficiente requiere justificación específica.",
        ),
        "anclajes_corte_directo": (
            ["V_kN", "n"],
            "Reparto ideal de corte directo entre fijaciones equivalentes; excluye torsión y tracción.",
        ),
        "placa_contacto": (
            ["N_kN", "ancho_m", "largo_m"],
            "Presión media bajo placa con contacto completo.",
        ),
    }
    claves, alcance = modelos[tipo]
    a = {}
    for k in claves:
        par = caso.get("datos", {}).get(k, {})
        if (
            par.get("estado") != "verificado"
            or not par.get("fuente")
            or par.get("valor") is None
        ):
            return alcance, [f"POR VERIFICAR: {k}. Sin resultado de cálculo."]
        a[k] = float(par["valor"])
        if not math.isfinite(a[k]) or a[k] < 0:
            raise ValueError(f"Parámetro inválido: {k}")
    positivos = {
        "L_m",
        "tributario_m",
        "E_GPa",
        "I_m4",
        "B_m",
        "ancho_m",
        "largo_m",
        "n",
    }
    if any(a[k] <= 0 for k in positivos.intersection(a)):
        raise ValueError(
            "Las longitudes resistentes, rigideces y cantidades deben ser positivas."
        )
    if tipo == "viga_simple":
        L = a["L_m"]
        q = (a["gamma_G"] * a["G_kPa"] + a["gamma_Q"] * a["Q_kPa"]) * a["tributario_m"]
        qs = (a["G_kPa"] + a["Q_kPa"]) * a["tributario_m"]
        flecha = 5 * qs * 1000 * L**4 / (384 * a["E_GPa"] * 1e9 * a["I_m4"]) * 1000
        r = [
            f"q = (gG·G + gQ·Q) b = {q:.3f} kN/m",
            f"M = q L²/8 = {q * L**2 / 8:.3f} kN·m",
            f"V = q L/2 = {q * L / 2:.3f} kN",
            f"Flecha = 5 qs L⁴/(384 EI) = {flecha:.3f} mm",
        ]
    elif tipo == "zapata_centrada":
        r = [f"p = N/(B L) = {a['N_serv_kN'] / (a['B_m'] * a['L_m']):.3f} kPa"]
    elif tipo == "presion_lateral":
        fuerza = a["presion_kPa"] * a["area_m2"]
        r = [
            f"F = p A = {fuerza:.3f} kN",
            f"M = F h = {fuerza * a['brazo_m']:.3f} kN·m",
        ]
    elif tipo == "corte_basal":
        r = [f"V = C W = {a['coeficiente'] * a['peso_sismico_kN']:.3f} kN"]
    elif tipo == "anclajes_corte_directo":
        if a["n"] < 1 or not a["n"].is_integer():
            raise ValueError("Cantidad de anclajes inválida")
        r = [f"V por fijación = V/n = {a['V_kN'] / a['n']:.3f} kN"]
    else:
        r = [f"p = N/(b l) = {a['N_kN'] / (a['ancho_m'] * a['largo_m']):.3f} kPa"]
    return alcance, r


def emitir(base, f):
    exigir(f, "1")
    exigir(f, "4")
    destino = base / "04_plano/memoria_criterios.pdf"
    estilos = getSampleStyleSheet()
    flujo = []

    def agregar(s, estilo="BodyText"):
        flujo.append(Paragraph(escape(str(s)), estilos[estilo]))
        if estilo != "Heading2":
            flujo.append(Spacer(1, 2 * mm))

    agregar("Memoria de criterios y supuestos", "Title")
    agregar(
        f["titulo"] + " · " + f["plano"]["codigo"] + " · Rev " + f["plano"]["revision"]
    )
    agregar(
        "Predimensionamiento preliminar para revisión de Ingeniería. No apto para construcción."
    )
    agregar(f["solucion"])
    for titulo, items in [
        (
            "Dimensiones referenciales",
            [
                f"{k}: {v['valor']} {v['unidad']} · {v['origen']}"
                for k, v in f["medidas"].items()
            ],
        ),
        ("Criterios y bases", f.get("criterios", [])),
        ("Estudios e inspecciones", f["estudios"]),
    ]:
        agregar(titulo, "Heading2")
        for item in items:
            agregar(item)
    for caso in f.get("calculos", []):
        agregar(caso["nombre"], "Heading2")
        alcance, resultados = calcular(caso)
        agregar(alcance)
        for k, v in caso.get("datos", {}).items():
            agregar(
                f"{k}: {v.get('valor', 'pendiente')} · {v.get('estado', 'pendiente')} · {v.get('fuente', 'fuente pendiente')}"
            )
        for i in resultados:
            agregar(i)
    agregar("Supuestos y verificaciones pendientes", "Heading2")
    for item in f["pendientes"]:
        agregar(item)
    if not f.get("calculos"):
        agregar(
            "Sin cálculos emitidos. Faltan datos para sustentar el predimensionamiento."
        )
    SimpleDocTemplate(
        str(destino),
        pagesize=A4,
        title=f["titulo"],
        leftMargin=21 * mm,
        rightMargin=21 * mm,
    ).build(flujo)
    verificar_pdf(destino)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("proyecto", type=Path)
    args = p.parse_args()
    emitir(args.proyecto, leer(args.proyecto))
