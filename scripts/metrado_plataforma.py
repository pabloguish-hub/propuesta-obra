"""Cubicación de la disposición rectangular descrita en vistas_plataforma."""

from dataclasses import dataclass
from pathlib import Path
from comun import exigir_perfiles

ARS5 = "https://proindar.cl/productos/pisos-industriales/grating"


@dataclass(frozen=True)
class Partida:
    id: str
    nombre: str
    unidad: str
    base: str
    formula: str
    valor: object


def cantidades(f):
    exigir_perfiles(f)
    perfiles = f["perfiles_estructura"]
    borde = perfiles["bordes"]
    pilar = perfiles["pilares"]
    p = next(el for el in f["elementos"] if el["id"] == "P1")
    largo, ancho = (f["medidas"][p[k]] for k in ("largo", "ancho"))
    if any(m["unidad"] != "m" or m["valor"] <= 0 for m in (largo, ancho)):
        raise ValueError("Expresar la huella en metros positivos.")
    l, w = largo["valor"], ancho["valor"]
    if f["plano"].get("grating", "ARS-5") != "ARS-5":
        raise ValueError(
            "Verificar la ficha del grating antes de emitir su metrado y detalle."
        )
    a = l * w
    # Fila 6–20 de Parámetros. Variables pendientes se mantienen vacías.
    inputs = [
        ("Largo de empalme L", "m", l, largo["origen"]),
        ("Ancho W", "m", w, ancho["origen"]),
        (
            "Masa unitaria ARS-5 dimensionado",
            "kg/m²",
            33,
            "Proindar · ficha de grating ARS, fila ARS-5",
        ),
        ("Altura de pilar H", "m", None, "Medir entre las cotas de placa y viga."),
        ("Espesor del radier e", "m", None, "Definir por diseño civil."),
        (
            "Área a descontar del radier Aex",
            "m²",
            None,
            "Huella total ocupada por pedestales, juntas y reservas dentro de R1. Ingresar 0 si se verifica que no hay descuento.",
        ),
        ("Base granular compactada t", "m", None, "Espesor medio de base."),
        (
            "Área a descontar de la base Ab",
            "m²",
            None,
            "Definir interrupciones a nivel de base.",
        ),
        ("Volumen de zapata por apoyo Vz", "m³", None, "Volumen de una zapata típica."),
        (
            "Volumen adicional de pedestal Vp",
            "m³",
            None,
            "Sobre zapata, excluyendo la intersección. Ingresar 0 si se elimina el pedestal.",
        ),
        (
            "Luz horizontal entre nudos B",
            "m",
            None,
            "Paño frontal de tensores entre centros de nudo.",
        ),
        (
            "Luz horizontal entre nudos 2",
            "m",
            None,
            "Paño lateral de diagonal entre centros de nudo.",
        ),
        (
            "Distancia vertical entre nudos h",
            "m",
            None,
            "Altura de arriostramientos, independiente de H.",
        ),
        (
            "Masa lineal de vigas de borde",
            "kg/m",
            borde.get("kg_m"),
            borde["designacion"] + " · " + borde.get("fuente", "Catálogo pendiente"),
        ),
        (
            "Masa lineal de vigas interiores",
            "kg/m",
            None,
            "Catálogo del perfil seleccionado por Ingeniería.",
        ),
    ]

    inputs.append(
        (
            "Masa lineal de pilares",
            "kg/m",
            pilar.get("kg_m"),
            pilar["designacion"] + " · " + pilar.get("fuente", "Catálogo pendiente"),
        )
    )

    # Las referencias varían con la fila de entrada, nunca con la presentación de resultados.
    def cell(n):
        return f"'Parámetros'!$D${n}"

    L, W, M, H, E, A, T, AB, VZ, VP, BX, BY, DH, MB, MI = [
        cell(i) for i in range(6, 21)
    ]

    def con(cond, op):
        return f'=IF({cond},{op},"")'

    filas = [
        (
            "G1",
            "Grating ARS-5 · cobertura nominal",
            "m²",
            "L × W, antes de recortes",
            f"={L}*{W}",
            a,
        ),
        (
            "G1",
            "Grating ARS-5 · masa referencial",
            "kg",
            "Área × 33 kg/m² dimensionado",
            f"={L}*{W}*{M}",
            a * 33,
        ),
        (
            "V1",
            "Vigas de borde · 4 piezas",
            "m",
            "2L + 2W, longitudes nominales",
            f"=2*({L}+{W})",
            2 * (l + w),
        ),
        (
            "V2",
            "Vigas interiores · 2 piezas",
            "m",
            "2W, antes de ajustes de unión",
            f"=2*{W}",
            2 * w,
        ),
        (
            "V1+V2",
            "Total vigas · 6 piezas",
            "m",
            "Bordes + interiores",
            f"=2*{L}+4*{W}",
            2 * l + 4 * w,
        ),
        (
            "V1+V2",
            "Masa de vigas",
            "kg",
            "Longitudes × masas lineales",
            con(f"AND({MB}>0,{MI}>0)", f"2*({L}+{W})*{MB}+2*{W}*{MI}"),
            None,
        ),
        (
            "B1",
            "Baranda · recorrido por nivel",
            "m",
            "L + 2W, tres lados libres",
            f"={L}+2*{W}",
            l + 2 * w,
        ),
        (
            "B1",
            "Rodapié · longitud de borde",
            "m",
            "L + 2W, tres lados libres",
            f"={L}+2*{W}",
            l + 2 * w,
        ),
        (
            "S1",
            "Pilares / placas base",
            "jgos.",
            "Un pilar y una placa por apoyo",
            "=4",
            4,
        ),
        (
            "S1",
            "Longitud total de pilares",
            "m",
            "4H, entre cotas de montaje",
            con(f"{H}>0", f"4*{H}"),
            None,
        ),
        (
            "T1",
            "Tensores · paño frontal B",
            "ud.",
            "Dos barras regulables en X",
            "=2",
            2,
        ),
        (
            "T1",
            "Longitud teórica de tensores",
            "m",
            "2 × hipotenusa del paño B",
            con(f"AND({BX}>0,{DH}>0)", f"2*SQRT({BX}^2+{DH}^2)"),
            None,
        ),
        (
            "D2",
            "Diagonal de perfil · paño lateral 2",
            "ud.",
            "Una diagonal, alternativa conceptual",
            "=1",
            1,
        ),
        (
            "D2",
            "Longitud teórica de diagonal",
            "m",
            "Hipotenusa del paño 2",
            con(f"AND({BY}>0,{DH}>0)", f"SQRT({BY}^2+{DH}^2)"),
            None,
        ),
        (
            "N1",
            "Encuentros de viga secundaria",
            "ud.",
            "Dos extremos por cada viga V2",
            "=2*2",
            4,
        ),
        (
            "N2",
            "Extremos de riostras a conectar",
            "ud.",
            "Tres riostras × dos extremos",
            "=3*2",
            6,
        ),
        ("R1", "Huella bruta del radier", "m²", "L × W", f"={L}*{W}", a),
        (
            "R1",
            "Perímetro exterior",
            "m",
            "2(L + W), geométrico",
            f"=2*({L}+{W})",
            2 * (l + w),
        ),
        (
            "R1",
            "Hormigón bruto por cm de espesor",
            "m³/cm",
            "Huella × 0,01 m",
            f"={L}*{W}*0.01",
            a * 0.01,
        ),
        (
            "R1",
            "Hormigón neto de radier",
            "m³",
            "(L × W - Aex) × e",
            con(f"AND({E}>0,ISNUMBER({A}),{A}>=0,{A}<{L}*{W})", f"({L}*{W}-{A})*{E}"),
            None,
        ),
        (
            "BG",
            "Base granular compactada",
            "m³",
            "(L × W - Ab) × t",
            con(
                f"AND({T}>0,ISNUMBER({AB}),{AB}>=0,{AB}<{L}*{W})", f"({L}*{W}-{AB})*{T}"
            ),
            None,
        ),
        ("F1", "Fundaciones propias", "ud.", "Un conjunto por pilar", "=4", 4),
        (
            "F1",
            "Hormigón de fundaciones",
            "m³",
            "4 × (Vz + Vp), apoyos iguales",
            con(f"AND({VZ}>0,ISNUMBER({VP}),{VP}>=0)", f"4*({VZ}+{VP})"),
            None,
        ),
        ("R1+F1", "Hormigón total neto", "m³", "Radier neto + fundaciones", None, None),
    ]
    i = next(i for i, r in enumerate(filas) if r[0] == "R1")
    filas[i:i] = [
        (
            "V1",
            "Masa de vigas de borde",
            "kg",
            borde["designacion"] + " · 2(L + W) × masa lineal",
            con(f"{MB}>0", f"2*({L}+{W})*{MB}"),
            2 * (l + w) * borde["kg_m"] if borde.get("kg_m") else None,
        ),
        (
            "S1",
            "Masa de pilares",
            "kg",
            pilar["designacion"] + " · 4H × masa lineal",
            con(f"AND({H}>0,{cell(21)}>0)", f"4*{H}*{cell(21)}"),
            None,
        ),
    ]
    partidas = [Partida(*r) for r in filas]
    return inputs, partidas


def editar_cubicacion(f, destino):
    import xlsxwriter

    inputs, rows = cantidades(f)
    with xlsxwriter.Workbook(str(destino)) as book:
        main = book.add_worksheet("Cubicación")
        par = book.add_worksheet("Parámetros")

        def fmt(**kwargs):
            return book.add_format(
                dict(
                    font_name="Helvetica Neue", font_size=10, valign="vcenter", **kwargs
                )
            )

        head = fmt(bold=True, bg_color="#E4EAE9")
        title = fmt(bold=True, bottom=1)
        title.set_font_size(14)
        num = fmt(num_format="0.00")
        data = fmt(num_format="0.00", font_color="#145987", bg_color="#EDF6FC")
        plain = fmt()
        link = fmt(underline=True, font_color="#145987")
        for sh, widths, caption in [
            (
                main,
                [12, 43, 13, 15, 53],
                "Cubicación de obra · "
                + f["plano"]["codigo"]
                + " · Rev "
                + f["plano"]["revision"],
            ),
            (par, [43, 14, 16, 110], "Datos de geometría, catálogo y levantamiento"),
        ]:
            sh.hide_gridlines(2)
            sh.set_column(0, 0, 2)
            for i, width in enumerate(widths, 1):
                sh.set_column(i, i, width, plain)
            sh.merge_range(1, 1, 1, len(widths), caption, title)
            sh.write(2, 1, sh.name)
            sh.freeze_panes(5, 2)
            sh.set_landscape()
            sh.fit_to_pages(1, 1)
        par.set_row(1, 22)
        main.set_row(1, 22)
        par.write_row(
            "B5", ["Parámetro", "Unidad", "Valor", "Procedencia o dato requerido"], head
        )
        for i, (label, unit, val, source) in enumerate(inputs, 5):
            par.write_row(i, 1, [label, unit])
            par.write(i, 3, val, data)
            if i == 7:
                par.write_url(i, 4, ARS5, link, source)
            else:
                par.write(i, 4, source)
            par.data_validation(
                i,
                3,
                i,
                3,
                {
                    "validate": "decimal",
                    "criteria": ">=" if i in (10, 12, 14) else ">",
                    "value": 0,
                },
            )
        main.write(
            "B4",
            "Celda de cantidad vacía = falta un dato de diseño. Cantidades instaladas, sin merma ni reserva de compra.",
        )
        main.write_row(
            "B5", ["Marca", "Partida", "Unidad", "Cantidad", "Criterio"], head
        )
        for i, r in enumerate(rows, 6):
            main.write_row(f"B{i}", [r.id, r.nombre, r.unidad])
            formula = r.formula
            if not formula:
                rad = 6 + next(
                    j
                    for j, k in enumerate(rows)
                    if k.nombre == "Hormigón neto de radier"
                )
                fund = i - 1
                formula = f'=IF(COUNT(E{rad},E{fund})=2,E{rad}+E{fund},"")'
            # Si se borra la huella de prueba, sus partidas vuelven a quedar pendientes.
            requeridos = [
                ref
                for ref in (
                    "'Parámetros'!$D$6",
                    "'Parámetros'!$D$7",
                    "'Parámetros'!$D$8",
                )
                if ref in formula
            ]
            if requeridos:
                validos = ",".join(ref + ">0" for ref in requeridos)
                formula = f'=IF(AND({validos}),{formula[1:]},"")'
            main.write_formula(
                f"E{i}", formula, num, "" if r.valor is None else r.valor
            )
            main.write(f"F{i}", r.base)
        for j, (item, unit, criterio) in enumerate(PENDIENTES, len(rows) + 6):
            main.write_row(f"B{j}", ["P/D", item, unit, None, criterio])
        main.autofilter(4, 1, len(rows) + len(PENDIENTES) + 4, 5)


PENDIENTES = [
    (
        "Armaduras de hormigón",
        "kg",
        "Requiere planilla de barras, largos y masas unitarias.",
    ),
    (
        "Excavación y relleno",
        "m³",
        "Requiere topografía, cotas y geometría de excavación.",
    ),
    (
        "Moldajes en contacto",
        "m²",
        "Requiere geometría y caras efectivamente encofradas.",
    ),
    (
        "Pernos, anclajes y soldaduras",
        "ud. / m",
        "Requiere detalle aprobado de uniones y anclajes.",
    ),
    (
        "Fijaciones de grating",
        "ud.",
        "Según modulación, apoyos y sistema del fabricante.",
    ),
    ("Placas, cartelas y riostras", "kg", "Requiere espesores, secciones y despiece."),
    (
        "Juntas y sellos",
        "m",
        "Requiere despiece de juntas y perímetro de cada reserva.",
    ),
]


if __name__ == "__main__":
    import argparse

    from comun import leer

    parser = argparse.ArgumentParser()
    parser.add_argument("proyecto", type=Path)
    b = parser.parse_args().proyecto
    ficha = leer(b)
    editar_cubicacion(
        ficha, b / "04_plano" / ("cubicacion_" + ficha["plano"]["revision"] + ".xlsx")
    )
