import argparse
from pathlib import Path
from comun import config, fecha
from plano import emitir


def ejemplo():
    cfg = config()
    origen = "Geometría ficticia del patrón gráfico"
    f = dict(
        titulo="Patrón de calibración · plataforma y base",
        sector="Ejercicio gráfico sin emplazamiento",
        autor=cfg["autor"],
        cargo=cfg["cargo"],
        organizacion=cfg["organizacion"],
        fecha=fecha()[:10],
        solucion="Módulo ficticio para comparar viñeta, lectura de cotas, espesores y escala de impresión.",
        estudios=["En una obra real, levantar cotas, interferencias y apoyos."],
        pendientes=[
            "Validar formato y jerarquía gráfica con el ITO.",
            "Todas las dimensiones de este patrón son ficticias.",
        ],
        perfiles_estructura={
            rol: {"designacion": "Por definir · patrón gráfico"}
            for rol in ("pilares", "bordes")
        },
        medidas={
            k: dict(valor=v, unidad="m", origen=origen)
            for k, v in [
                ("largo", 3),
                ("ancho", 2),
                ("altura", 1.2),
                ("espesor", 0.15),
                ("h_baranda", 1),
            ]
        },
    )
    f["elementos"] = [
        dict(
            id="P1",
            tipo="plataforma",
            largo="largo",
            ancho="ancho",
            alto="altura",
            rotulo="P1",
        ),
        dict(
            id="B1",
            tipo="baranda",
            largo="largo",
            alto="h_baranda",
            z="altura",
            postes=4,
            rotulo="B1",
        ),
        dict(
            id="R1",
            tipo="radier",
            largo="largo",
            ancho="ancho",
            alto="espesor",
            z=-0.15,
            rotulo="R1",
            acotar=False,
        ),
    ]
    f["plano"] = dict(
        codigo="CAL-ES-PL-001",
        revision="A",
        notas=[
            "Unidades del modelo en metros. Imprimir en A1 al 100 %.",
            "Control físico: la cota de 3,00 m ocupa 150 mm en la vista 1:20.",
            "P1 plataforma · B1 baranda con rodapié · R1 radier.",
            "La geometría solo sirve para la revisión de estilo.",
        ],
        hojas=[
            dict(
                nombre="Planta y elevación",
                vistas=[
                    dict(
                        nombre="Planta de plataforma",
                        tipo="planta",
                        origen_mm=[67, 334],
                        titulo_dy_mm=125,
                        escala=20,
                        ids=["P1"],
                    ),
                    dict(
                        nombre="Elevación longitudinal",
                        tipo="elevacion",
                        origen_mm=[305, 175],
                        titulo_dy_mm=140,
                        escala=20,
                        ids=["P1", "B1", "R1"],
                    ),
                ],
            )
        ],
    )
    return f


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("salida", type=Path)
    a = p.parse_args()
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    emitir(a.salida.parent, ejemplo(), a.salida, calibracion=True)
