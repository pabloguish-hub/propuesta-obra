"""Detalles de coordinación de la plataforma rectangular. Vistas esquemáticas, mm de papel."""

from metrado_plataforma import cantidades
from reportlab.lib.units import mm
from vistas_plataforma import (
    ACERO,
    BLANCO,
    COTA,
    GRIS,
    TINTA,
    Hoja,
    marco,
    tabla,
    seccion_doble_te,
)


def punto(d, x, y, r=1.5):
    d.c.saveState()
    d.c.setLineWidth(0.35 * mm)
    d.c.circle(x * mm, (d.alto - y) * mm, r * mm, stroke=1, fill=0)
    d.c.restoreState()


def perfil_i(d, x, y, b, h):
    t = b * 0.12
    pts = [
        (0, 0),
        (b, 0),
        (b, t),
        (b * 0.56, t),
        (b * 0.56, h - t),
        (b, h - t),
        (b, h),
        (0, h),
        (0, h - t),
        (b * 0.44, h - t),
        (b * 0.44, t),
        (0, t),
    ]
    d.trazo([(x + a, y + c) for a, c in pts], 0.55, TINTA, ACERO)


def grating(d):
    d.encabezado(25, 51, 286, "G1  /  GRATING ARS-5 · PLANTA Y CORTE LOCAL")
    d.rect(46, 75, 139, 70, 0.5)
    for y in range(80, 144, 6):
        d.rect(46, y, 139, 0.8, 0.2, TINTA, ACERO)
    for x in range(50, 185, 20):
        d.trazo([(x, 75), (x, 145)], 0.48, GRIS)
    d.cota((50, 75), (70, 75), -8, "100")
    d.cota((46, 80), (46, 86), 12, "30")
    d.llamada([(164, 122), (197, 106), (222, 106)], "Pletina portante")
    d.llamada([(130, 106), (153, 91), (187, 91)], "Barra transversal")
    d.trazo([(52, 155), (172, 155)], 0.55, COTA)
    d.trazo([(172, 155), (167, 153), (167, 157)], 0.3, COTA, COTA)
    d.txt(60, 164, "Dirección portante de apoyo a apoyo", 3.5)
    perfil_i(d, 79, 195, 36, 27)
    for x in range(72, 132, 9):
        d.rect(x, 184, 1.9, 11, 0.35, TINTA, ACERO)
    d.trazo([(68, 184), (135, 184)], 0.5)
    # Fijación por apriete, corte simbólico. Verificar modelo compatible con el apoyo.
    d.trazo([(112, 183), (112, 181), (124, 181), (124, 183)], 0.6)
    d.trazo([(118, 181), (118, 201), (108, 201), (108, 199)], 0.55)
    d.llamada([(118, 201), (144, 216), (203, 216)], "Clip y perno / tipo por confirmar")
    d.llamada([(100, 187), (145, 178), (195, 178)], "Pletina 32 × 3 mm")
    d.llamada([(102, 195), (145, 203), (195, 203)], "Asiento sobre ala")
    d.parrafo(
        27,
        232,
        275,
        "Paso entre pletinas 30 mm y entre barras transversales 100 mm. Revisar luz libre y carga de servicio con tabla ARS-5. Definir apoyo mínimo, modulación, ribete y fijaciones con proveedor.",
        3.8,
    )


def vigas(d, perfil):
    d.encabezado(331, 51, 292, "N1  /  VIGA SECUNDARIA A VIGA DE BORDE")
    if perfil.get("forma") == "doble_te":
        k = 75 / perfil["h_mm"]
        ancho = perfil["b_mm"] * k
        seccion_doble_te(
            d, 409 - ancho / 2, 91, ancho, 75, perfil["tw_mm"] * k, perfil["tf_mm"] * k
        )
    else:
        perfil_i(d, 385, 91, 48, 75)
    d.rect(410, 110, 121, 32, 0.55, TINTA, ACERO)
    d.rect(429, 106, 102, 4, 0.55, TINTA, ACERO)
    d.rect(429, 142, 102, 4, 0.55, TINTA, ACERO)
    d.rect(412, 113, 34, 26, 0.45, TINTA, "#C8D2D1")
    for y in (119, 132):
        punto(d, 436, y, 2.4)
    d.trazo([(413, 113), (413, 138)], 1.2, COTA)
    d.llamada([(405, 95), (389, 74), (345, 74)], "V1 / " + perfil["designacion"])
    d.llamada([(493, 106), (516, 87), (603, 87)], "V2 / viga interior", "der")
    d.llamada([(436, 132), (476, 161), (603, 161)], "Pernos de unión simbólicos", "der")
    d.llamada([(415, 135), (386, 182), (340, 182)], "Placa de alma soldada a V1")
    d.parrafo(
        333,
        202,
        282,
        "Alternativa de unión simple de corte. La reacción de V2 pasa por los pernos a la placa y por la soldadura al alma de V1. Confirmar rotación, excentricidad, acceso de montaje y recorte del ala.",
        3.8,
    )
    d.parrafo(
        333,
        231,
        282,
        "AISC 360-22, capítulos F, G y J. Revisar flexión y corte de las vigas, pandeo lateral, flecha y vibración. En el nudo verificar corte de pernos, aplastamiento, desgarro, bloque de corte y soldadura.",
        3.8,
    )


def riostras(d):
    d.encabezado(25, 278, 286, "T1 / D2  ·  ARRIOSTRAMIENTO EN DOS PLANOS")
    for x, w in ((43, 131), (202, 84)):
        d.rect(x, 318, w, 5, 0.45, TINTA, ACERO)
        for xx in (x, x + w - 5):
            d.rect(xx, 323, 5, 57, 0.45, TINTA, ACERO)
            d.rect(xx - 4, 380, 13, 3, 0.4, TINTA, ACERO)
        d.trazo([(x, 386), (x + w, 386)], 0.3, GRIS)
    d.trazo([(47, 377), (170, 325)], 0.75)
    d.trazo([(47, 325), (170, 377)], 0.75)
    for a, b, ang in [(79, 364, 23), (79, 339, -23)]:
        d.c.saveState()
        d.c.translate(a * mm, (d.alto - b) * mm)
        d.c.rotate(ang)
        d.c.rect(-5 * mm, -1.4 * mm, 10 * mm, 2.8 * mm, fill=0)
        d.c.restoreState()
    d.trazo([(207, 378), (282, 325), (282, 329), (207, 382)], 0.45, TINTA, ACERO)
    d.txt(45, 308, "FRENTE B  /  TENSORES EN X", 3.5, "Helvetica-Bold")
    d.txt(200, 308, "COSTADO 2  /  DIAGONAL", 3.5, "Helvetica-Bold")
    d.parrafo(
        27,
        402,
        281,
        "AISC 360-22, capítulos D y E. T1 trabaja a tracción. La barra activa alterna con el sentido de la acción. Verificar rosca, sección neta, terminal, contratuerca y regulación. D2 es un perfil para tracción y compresión. Revisar esbeltez y pandeo en ambos planos.",
        3.8,
    )
    d.parrafo(
        27,
        435,
        281,
        "Las luces se miden entre centros de nudos. La altura de montaje, los largos de corte y el ajuste de los tensores quedan pendientes. Confirmar la estabilidad global y la torsión del módulo.",
        3.8,
    )

    d.txt(29, 471, "T1  /  TERMINAL Y REGULACIÓN", 3.4, "Helvetica-Bold")
    d.trazo([(42, 487), (75, 487)], 0.9)
    d.trazo(
        [
            (75, 487),
            (83, 483),
            (109, 483),
            (117, 487),
            (109, 491),
            (83, 491),
            (75, 487),
        ],
        0.55,
    )
    d.trazo([(107, 487), (150, 487)], 0.75)
    d.trazo(
        [
            (150, 487),
            (156, 483),
            (166, 483),
            (170, 487),
            (166, 491),
            (156, 491),
            (150, 487),
        ],
        0.55,
    )
    punto(d, 163, 487, 1.6)
    d.txt(75, 501, "Cuerpo regulable", 3.2)
    d.txt(149, 501, "Horquilla y pasador", 3.2)


def cartela(d):
    d.encabezado(331, 278, 292, "N2  /  CARTELA DE RIOSTRA EN NUDO")
    d.rect(363, 314, 9, 77, 0.48, TINTA, ACERO)
    d.rect(372, 312, 97, 8, 0.48, TINTA, ACERO)
    d.trazo([(372, 321), (428, 321), (372, 364)], 0.5, TINTA, "#CED7D6")
    d.trazo([(376, 328), (386, 322), (463, 376), (453, 382)], 0.55, TINTA, ACERO)
    for x, y in ((387, 332), (398, 340)):
        punto(d, x, y, 2)
    d.trazo([(373, 321), (419, 321)], 0.8, COTA)
    d.llamada([(407, 326), (445, 300), (509, 300)], "Cartela a viga y pilar")
    d.llamada([(443, 367), (484, 353), (564, 353)], "D2 / perfil diagonal")
    d.llamada([(388, 333), (380, 374), (341, 374)], "Eje del nudo")
    d.parrafo(
        333,
        403,
        282,
        "Dimensionar cartela y soldaduras para las fuerzas de la riostra y su excentricidad. Revisar sección neta, fluencia, bloque de corte y pandeo de cartela. La unión de T1 requiere terminal compatible con la barra y el tensor.",
        3.8,
    )
    d.parrafo(
        333,
        449,
        282,
        "N1 y N2 ilustran el tipo de unión. El cálculo y los planos de taller fijarán espesores, diámetro y cantidad de pernos, distancias a borde y tamaño efectivo de soldaduras.",
        3.8,
    )


def corte_radier(d):
    d.encabezado(25, 51, 286, "H1  /  RADIER SOBRE TERRENO · SECCIÓN")
    x, u, y = 45, 265, 111
    d.rect(x, y, u - x, 22, 0.65, TINTA, "#E4E0D7")
    d.rect(x, 133, u - x, 19, 0.4, GRIS, "#EEEDE4")
    for k in range(x + 2, u - 7, 8):
        d.trazo([(k, 149), (k + 5, 138)], 0.22, GRIS)
        d.trazo([(k, 160), (k + 8, 152)], 0.25, GRIS)
    d.trazo([(x, 152), (u, 152)], 0.55)
    d.trazo([(x + 5, 124), (u - 5, 124)], 0.52, COTA)
    for k in range(53, 260, 14):
        punto(d, k, 122, 1)
    d.cota((45, 111), (45, 133), 11, "e")
    d.cota((265, 133), (265, 152), -12, "t")
    d.llamada([(135, 111), (153, 90), (225, 90)], "Cota terminada y pendiente")
    d.llamada([(168, 124), (191, 173), (263, 173)], "Refuerzo según diseño")
    d.llamada([(79, 151), (70, 176), (32, 176)], "Sello recibido")
    d.parrafo(
        27,
        195,
        273,
        "e = espesor del radier. t = espesor de base compactada. Definir ambos con las cargas de uso y el suelo. Indicar pendiente, puntos de descarga, acabado y juntas en el plano definitivo.",
        3.8,
    )
    d.parrafo(
        27,
        225,
        273,
        "NCh170:2016. Especificar resistencia, clase de exposición, consistencia y controles de recepción. El plan de curado debe considerar viento, temperatura y protección de la superficie.",
        3.8,
    )


def pedestal(d):
    d.encabezado(331, 51, 292, "H2  /  PEDESTAL, ANCLAJE Y JUNTA PERIMETRAL")
    d.rect(448, 116, 37, 56, 0.5, TINTA, "#E5E1D7")
    d.rect(422, 172, 90, 22, 0.6, TINTA, "#E5E1D7")
    for x in (455, 478):
        d.trazo([(x, 187), (x, 123)], 0.55, COTA)
    d.trazo([(428, 188), (506, 188)], 0.55, COTA)
    for x in range(431, 504, 10):
        punto(d, x, 185, 1)
    for yy in (133, 148, 163):
        d.trazo([(454, yy), (479, yy)], 0.38, COTA)
    for x in (459, 474):
        d.trazo([(x, 110), (x, 148), (x + 3, 148)], 0.55)
    d.rect(446, 111, 41, 3, 0.55, TINTA, ACERO)
    d.rect(447, 114, 39, 2, 0.28, GRIS)
    d.rect(463, 81, 6, 30, 0.45, TINTA, ACERO)
    for x, w in [(346, 98), (489, 116)]:
        d.rect(x, 126, w, 14, 0.45, TINTA, "#E5E1D7")
        d.rect(x, 140, w, 8, 0.25, GRIS)
    d.llamada([(444, 129), (418, 111), (341, 111)], "Junta de aislamiento")
    d.llamada(
        [(473, 139), (523, 101), (611, 101)], "Anclaje / embebido por cálculo", "der"
    )
    d.llamada([(452, 115), (426, 88), (343, 88)], "Grout bajo placa")
    d.llamada([(451, 182), (421, 207), (342, 207)], "Armadura esquemática")
    d.llamada([(478, 149), (535, 187), (611, 187)], "Estribo / paso por cálculo", "der")
    d.llamada([(485, 155), (532, 172), (610, 172)], "Pedestal F1", "der")
    d.parrafo(
        333,
        224,
        281,
        "NCh430:2026. Dimensionar zapata y pedestal con reacciones de cálculo. Revisar flexión, corte, punzonamiento, desarrollo, recubrimiento y anclajes. Definir acero, diámetros, separación, empalmes y geometría con geotecnia.",
        3.8,
    )


def secuencia(d):
    d.encabezado(25, 278, 287, "H3  /  CONTROLES DEL HORMIGONADO")
    yy = 299
    for i, (titulo, txt) in enumerate(
        [
            (
                "Antes del vaciado",
                "Recibir sello y compactación. Revisar moldaje, pendientes, limpieza, separadores, armaduras, juntas, plantilla de anclajes y cotas. Registrar la liberación del frente.",
            ),
            (
                "Recepción del hormigón",
                "Contrastar guía de despacho y especificación. Registrar lote, hora, consistencia, muestreo y ensayos previstos en el plan de control.",
            ),
            (
                "Colocación y compactación",
                "Coordinar la secuencia de paños, controlar segregación y consolidar alrededor de insertos. Mantener posición de barras y pernos durante el vaciado.",
            ),
            (
                "Terminación y recepción",
                "Ejecutar las juntas de proyecto, proteger e iniciar el curado. Registrar condiciones, método y duración. Liberar cargas con resultados y criterio de Ingeniería.",
            ),
        ],
        1,
    ):
        d.burbuja(33, yy - 1, str(i))
        d.txt(43, yy, titulo, 4.3, "Helvetica-Bold")
        yy = d.parrafo(43, yy + 9, 259, txt, 3.8) + 13


def junta(d):
    d.encabezado(331, 278, 292, "H4  /  RESERVA EN EL RADIER · PLANTA LOCAL")
    d.rect(363, 313, 128, 90, 0.43, GRIS, "#EEECE5")
    d.rect(385, 329, 84, 57, 0.45, TINTA, BLANCO)
    d.rect(389, 333, 76, 49, 0.45, TINTA, "#D4CFC4")
    d.rect(406, 343, 42, 27, 0.45, TINTA, ACERO)
    for a in (412, 442):
        for b in (348, 365):
            punto(d, a, b, 1.4)
    d.llamada([(417, 340), (480, 301), (596, 301)], "Pedestal, ver H2", "der")
    d.llamada([(467, 371), (502, 365), (612, 365)], "Reserva + junta / Aex", "der")
    d.llamada([(377, 391), (407, 418), (485, 418)], "Radier R1")
    d.parrafo(
        333,
        443,
        284,
        "Descontar del radier únicamente la intersección real de cada reserva con la huella. Cubicar la zapata y el pedestal por separado y sumar sus volúmenes sin duplicar el encuentro. La base granular puede tener un descuento distinto.",
        3.8,
    )


def emitir_detalles(c, base, f, h, n, estilo):
    d = Hoja(c, estilo["hoja_mm"][1])
    marco(d, f, f["plano"], h, n)
    steel = h["disciplina"] == "estructuras"
    for vista in (
        (grating, riostras, cartela)
        if steel
        else (corte_radier, pedestal, secuencia, junta)
    ):
        vista(d)
    if steel:
        vigas(d, f["perfiles_estructura"]["bordes"])
    d.trazo([(321, 44), (321, 512)], 0.22, GRIS)
    d.trazo([(23, 265), (624, 265)], 0.22, GRIS)
    d.txt(
        25,
        529,
        "DETALLES SIN ESCALA   /   LAS COTAS DE CATÁLOGO SE EXPRESAN EN mm",
        3.6,
        "Helvetica-Bold",
        COTA,
    )
    d.encabezado(647, 51, 171, "CUBICACIÓN  /  " + ("ACERO" if steel else "OBRA CIVIL"))
    _, partidas = cantidades(f)
    civil_inicio = next(i for i, p in enumerate(partidas) if p.id == "R1")
    filas = partidas[:civil_inicio] if steel else partidas[civil_inicio:]
    rows = [
        (
            p.nombre,
            p.unidad,
            (
                str(round(p.valor, 3)).replace(".", ",")
                if p.valor is not None
                else "P/D"
            ),
        )
        for p in filas
    ]
    y = tabla(d, 647, 61, [111, 24, 36], ["PARTIDA", "UN.", "CANT."], rows)
    y = (
        d.parrafo(
            648,
            y + 10,
            167,
            "P/D = pendiente de diseño. Cantidades nominales del módulo de prueba. Ver planilla editable para el desarrollo de cada partida.",
            3.6,
        )
        + 9
    )
    d.encabezado(647, y, 171, "BASE DE CUBICACIÓN")
    for par in h["bases"]:
        y = d.parrafo(648, y + 10, 168, par, 3.6)
    y += 13
    d.encabezado(647, y, 171, "REFERENCIAS DE REVISIÓN")
    for name, url in h["fuentes"]:
        y += 11
        d.txt(648, y, name, 3.4, "Helvetica-Bold", COTA)
        d.c.linkURL(
            url,
            (647 * mm, (d.alto - y - 1) * mm, 818 * mm, (d.alto - y + 5) * mm),
            relative=0,
        )
    if y > 534:
        raise ValueError("Cubicación fuera del marco A1")
