"""Vistas coordinadas para propuestas de plataformas con radier. Papel en mm."""

from math import hypot
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from comun import interno

TINTA = "#20292E"
GRIS = "#697477"
TENUE = "#AEB7B7"
COTA = "#C54D28"
ACERO = "#E3E9E8"
BLANCO = "#FFFFFF"


class Hoja:
    def __init__(self, canvas, alto):
        self.c = canvas
        self.alto = alto

    def trazo(
        self, puntos, ancho=0.32, color=TINTA, relleno=None, guion=None, cerrado=False
    ):
        self.c.saveState()
        self.c.setLineWidth(ancho * mm)
        self.c.setStrokeColor(HexColor(color))
        if guion:
            self.c.setDash([v * mm for v in guion])
        cam = self.c.beginPath()
        for i, (x, y) in enumerate(puntos):
            op = cam.moveTo if i == 0 else cam.lineTo
            op(x * mm, (self.alto - y) * mm)
        if cerrado or relleno:
            cam.close()
        if relleno:
            self.c.setFillColor(HexColor(relleno))
        self.c.drawPath(cam, stroke=1, fill=bool(relleno))
        self.c.restoreState()

    def rect(self, x, y, w, h, ancho=0.28, color=TINTA, relleno=None, guion=None):
        self.trazo(
            [(x, y), (x + w, y), (x + w, y + h), (x, y + h)],
            ancho,
            color,
            relleno,
            guion,
            True,
        )

    def txt(self, x, y, t, alto=3.1, tipo="Helvetica", color=TINTA, centrar=False):
        self.c.saveState()
        self.c.setFillColor(HexColor(color))
        self.c.rotulacion.escribir(
            self.c, x * mm, (self.alto - y) * mm, t, alto * mm, centrar
        )
        self.c.restoreState()

    def parrafo(self, x, y, w, texto, alto=3.0):
        for s in self.c.rotulacion.lineas(texto, alto * mm, w * mm):
            self.txt(x, y, s, alto)
            y += alto * 1.5
        return y

    def burbuja(self, x, y, texto, r=4.7):
        self.c.saveState()
        self.c.setLineWidth(0.25 * mm)
        self.c.setFillColor(HexColor(BLANCO))
        self.c.setStrokeColor(HexColor(GRIS))
        self.c.circle(x * mm, (self.alto - y) * mm, r * mm, stroke=1, fill=1)
        self.c.restoreState()
        self.txt(x, y + 1.25, texto, 3.6, centrar=True)

    def llamada(self, puntos, texto, alinear="izq"):
        self.trazo(puntos, 0.26, COTA)
        x, y = puntos[0]
        self.c.setFillColor(HexColor(COTA))
        self.c.circle(x * mm, (self.alto - y) * mm, 0.7 * mm, stroke=0, fill=1)
        x, y = puntos[-1]
        ancho = self.c.rotulacion.ancho(texto, 3.0 * mm) / mm
        self.txt(x - ancho if alinear == "der" else x, y - 1.4, texto, 3)

    def cota(self, a, b, offset, etiqueta):
        x, y = a
        u, v = b
        dist = hypot(u - x, v - y)
        dx, dy = (u - x) / dist, (v - y) / dist
        nx, ny = -dy, dx
        for cx, cy in (a, b):
            self.trazo(
                [
                    (cx + nx * 2, cy + ny * 2),
                    (cx + nx * (offset + 2), cy + ny * (offset + 2)),
                ],
                0.16,
                COTA,
            )
        ax, ay = x + nx * offset, y + ny * offset
        bx, by = u + nx * offset, v + ny * offset
        self.trazo([(ax, ay), (bx, by)], 0.2, COTA)
        for cx, cy, k in [(ax, ay, 1), (bx, by, -1)]:
            self.trazo(
                [
                    (cx, cy),
                    (cx + k * dx * 3 + nx * 0.65, cy + k * dy * 3 + ny * 0.65),
                    (cx + k * dx * 3 - nx * 0.65, cy + k * dy * 3 - ny * 0.65),
                ],
                0.1,
                COTA,
                COTA,
            )
        self.c.saveState()
        self.c.translate((ax + bx) * mm / 2, (self.alto - (ay + by) / 2) * mm)
        if abs(dy) > 0.9:
            self.c.rotate(90)
        self.c.setFillColor(HexColor(COTA))
        self.c.rotulacion.escribir(self.c, 0, 1.4 * mm, etiqueta, 3.5 * mm, True)
        self.c.restoreState()

    def rotulo(self, cx, y, titulo, escala):
        ancho = self.c.rotulacion.ancho(titulo, 4.3 * mm) / mm
        self.txt(cx, y, titulo, 4.3, "Helvetica-Oblique", centrar=True)
        self.trazo([(cx - ancho / 2 - 3, y + 1.8), (cx + ancho / 2 + 3, y + 1.8)], 0.38)
        self.txt(cx, y + 6.7, escala, 2.8, centrar=True)

    def encabezado(self, x, y, w, t):
        self.trazo([(x, y + 2.5), (x + w, y + 2.5)], 0.32)
        self.txt(x, y, t, 3.5, "Helvetica-Bold")

    def imagen(self, base, archivo, x, y, w, h):
        p = interno(base, archivo)
        with Image.open(p) as im:
            fac = min(w / im.width, h / im.height)
            iw, ih = im.width * fac, im.height * fac
        self.c.drawImage(
            str(p),
            (x + (w - iw) / 2) * mm,
            (self.alto - y - (h + ih) / 2) * mm,
            iw * mm,
            ih * mm,
            mask="auto",
        )


def marco(d, f, pl, h, numero):
    d.rect(12, 10, 817, 573, 0.5)
    d.trazo([(12, 32), (829, 32)], 0.32)
    d.txt(19, 24, h["nombre"].upper(), 5.6, "Helvetica-Bold")
    d.txt(620, 23, f["sector"], 3.4)
    d.trazo([(637, 32), (637, 543)], 0.28, GRIS)
    for y in (543, 568):
        d.trazo([(12, y), (829, y)], 0.36)
    for x in (245, 395, 674):
        d.trazo([(x, 543), (x, 583)], 0.28)
    d.txt(16, 548, "HISTORIAL DE EMISIONES", 2.8, "Helvetica-Bold")
    d.trazo([(12, 550), (245, 550)], 0.16, GRIS)
    d.trazo([(12, 557), (245, 557)], 0.16, GRIS)
    for xx in (25, 56):
        d.trazo([(xx, 550), (xx, 568)], 0.16, GRIS)
    for j, r in enumerate(pl["historial"][-2:]):
        yy = 554 + j * 7
        d.txt(17, yy, r["rev"], 3.2, "Helvetica-Bold")
        d.txt(28, yy, r["fecha"], 3)
        d.txt(60, yy, r["detalle"], 3)
    d.txt(17, 576, "ESTADO DE EMISIÓN", 2.8)
    d.txt(60, 577, "PRELIMINAR / REVISIÓN DE INGENIERÍA", 3.6, "Helvetica-Bold")
    d.txt(249, 549, "ORGANIZACIÓN / AUTOR DE LA PROPUESTA", 2.7)
    d.txt(249, 557, f["organizacion"], 4.2, "Helvetica-Bold")
    d.txt(249, 564, f["autor"] + " · " + f["cargo"], 3.3)
    d.txt(249, 577, "Cotas referenciales · Verificar en terreno", 3.2)
    d.txt(400, 550, "PROYECTO", 2.8)
    d.txt(400, 559, f["titulo"], 5, "Helvetica-Bold")
    d.txt(
        400,
        577,
        "PRELIMINAR – EMITIDO PARA REVISIÓN DE INGENIERÍA – NO APTO PARA CONSTRUCCIÓN",
        3.3,
        "Helvetica-Bold",
    )
    d.txt(680, 550, "CÓDIGO DE PLANO", 2.8)
    d.txt(680, 561, pl["codigo"], 5.2, "Helvetica-Bold")
    d.txt(
        680,
        577,
        f"REV {pl['revision']}    /    HOJA {numero} DE {len(pl['hojas'])}    /    A1",
        3.8,
        "Helvetica-Bold",
    )


def seccion_doble_te(d, x, y, ancho, alto, alma, ala):
    """Sección sin radios de acuerdo con la convención esquemática de la vista."""
    izq, der = (ancho - alma) / 2, (ancho + alma) / 2
    puntos = [
        (0, 0),
        (ancho, 0),
        (ancho, ala),
        (der, ala),
        (der, alto - ala),
        (ancho, alto - ala),
        (ancho, alto),
        (0, alto),
        (0, alto - ala),
        (izq, alto - ala),
        (izq, ala),
        (0, ala),
    ]
    d.trazo([(x + a, y + b) for a, b in puntos], 0.30, TINTA, ACERO, cerrado=True)


def planta(d, L, W, k, civil, grating, perfiles):
    """La geometría exterior se dibuja exactamente a escala. Los símbolos son convencionales."""
    w, h = L * k, W * k
    if not (145 <= w <= 300.1 and 85 <= h <= 205):
        raise ValueError(
            "Elegir una escala que permita acotar la planta dentro de la ventana."
        )
    x = 204 - w / 2
    y = 194 - h / 2
    u = x + w
    v = y + h
    d.rect(x, y - 13, w, 13, 0.18, GRIS, "#F2F4F3")
    for i in range(0, int(w) - 7, 7):
        d.trazo([(x + i, y - 1), (x + i + 6, y - 12)], 0.12, TENUE)
    d.txt(
        x + 9,
        y - 5,
        "E01   /   ENCUENTRO CON PLATAFORMA EXISTENTE",
        3.1,
        "Helvetica-Bold",
    )
    d.rect(x, y, w, h, 0.6, TINTA, "#F2F1EB" if civil else BLANCO)
    if not civil:
        # Trama de parrilla en planta. La separación es gráfica.
        for i in range(10, int(w), 10):
            d.trazo([(x + i, y), (x + i, v)], 0.10, TENUE)
        for j in range(3, int(h), 3):
            d.trazo([(x, y + j), (u, y + j)], 0.1, TENUE)
        for s in (0.33, 0.67):
            d.rect(x + w * s - 1.3, y, 2.6, h, 0.24, GRIS, ACERO)
        for p, q in [((x, y), (x, v)), ((x, v), (u, v)), ((u, v), (u, y))]:
            d.trazo([p, q], 0.95)
    else:
        for j in range(8, int(h) - 4, 13):
            for i in range(7 + (j % 3) * 3, int(w) - 4, 19):
                d.trazo(
                    [
                        (x + i, y + j),
                        (x + i + 1.6, y + j - 0.8),
                        (x + i + 1.3, y + j + 0.4),
                    ],
                    0.14,
                    TENUE,
                )
    for a, n in [(x, "1"), (u, "2")]:
        d.trazo([(a, y - 32), (a, v + 5)], 0.18, GRIS, guion=[9, 2, 1, 2])
        d.burbuja(a, y - 34, n)
    for a, n in [(y, "A"), (v, "B")]:
        d.trazo([(x - 19, a), (u + 8, a)], 0.18, GRIS, guion=[9, 2, 1, 2])
        d.burbuja(x - 21, a, n)
    for xf, yf in ((0.05, 0.07), (0.95, 0.07), (0.05, 0.93), (0.95, 0.93)):
        a = x + w * xf
        b = y + h * yf
        if civil:
            d.rect(a - 4, b - 4, 8, 8, 0.28, GRIS, guion=[2, 1])
        elif perfiles["pilares"].get("forma") == "doble_te":
            p = perfiles["pilares"]
            bw, hh, tw, tf = [
                p[key] * k / 1000 for key in ("b_mm", "h_mm", "tw_mm", "tf_mm")
            ]
            seccion_doble_te(d, a - bw / 2, b - hh / 2, bw, hh, tw, tf)
        else:
            d.rect(a - 2.4, b - 2.4, 4.8, 4.8, 0.42, TINTA, "#AEBAB8")
    d.cota((x, v), (u, v), 15, str(round(L * 1000)).replace(".", ","))
    d.cota((x, y), (x, v), 33, str(round(W * 1000)).replace(".", ","))
    # Traza del corte transversal, entre los límites A y B.
    sx = x + w * 0.05
    d.trazo([(sx, y - 16), (sx, v + 4)], 0.23, COTA, guion=[9, 2, 1, 2])
    ref = "C" if civil else "A"
    for sy in (y - 16, v + 4):
        d.trazo([(sx, sy), (sx + 6, sy)], 0.5, COTA)
        d.trazo(
            [(sx + 6, sy), (sx + 2.5, sy - 1.2), (sx + 2.5, sy + 1.2)], 0.2, COTA, COTA
        )
        d.txt(sx + 7, sy + 1, ref, 3.3, "Helvetica-Bold", COTA)
    d.llamada(
        [
            (x + w * 0.95, y + h * 0.07),
            (x + w * 0.95 - 9, y + h * 0.07 + 9),
            (x + w * 0.95 - 43, y + h * 0.07 + 9),
        ],
        "F1 / proyección" if civil else "S1 / " + perfiles["pilares"]["designacion"],
    )
    if not civil:
        d.llamada(
            [
                (x + w * 0.67, y + h * 0.77),
                (x + w * 0.67 - 10, y + h * 0.77 - 10),
                (x + w * 0.67 - 44, y + h * 0.77 - 10),
            ],
            "Viga secundaria",
        )
    if civil:
        for i, (a, b) in enumerate(((x, y), (u, y), (u, v), (x, v)), 1):
            d.txt(
                a + (4 if a == x else -14),
                b + (7 if b == y else -4),
                f"V{i}",
                3.1,
                "Helvetica-Bold",
            )
        d.rect(x + 36, y + h * 0.43, 99, 17, 0.18, GRIS, BLANCO)
        d.txt(
            x + 40, y + h * 0.43 + 6, "R1   /   RADIER PROPUESTO", 3.4, "Helvetica-Bold"
        )
        d.txt(
            x + 40,
            y + h * 0.43 + 12.6,
            f"Huella referencial   {L * W:.2f} m²".replace(".", ","),
            3.2,
        )
    else:
        d.rect(x + 19, y + h * 0.53, 83, 15, 0.16, GRIS, BLANCO)
        d.txt(
            x + 23,
            y + h * 0.53 + 6,
            f"P1   /   GRATING {grating}",
            3.3,
            "Helvetica-Bold",
        )
        d.txt(x + 23, y + h * 0.53 + 11.5, "Despiece por definir", 2.9)
    d.rotulo(
        204,
        v + 29,
        "PLANTA DE RADIER R1" if civil else "PLANTA DE ESTRUCTURA P1",
        f"ESCALA 1:{round(1000 / k)}   ·   COTAS EN mm",
    )
    # Barra gráfica de un tercio del largo, válida al reducir la impresión.
    longitud = L / 3
    barra = longitud * k
    izquierda = 204 - barra / 2
    nivel = v + 43
    for i in range(2):
        d.rect(
            izquierda + i * barra / 2,
            nivel,
            barra / 2,
            1.5,
            0.16,
            TINTA,
            BLANCO if i else TINTA,
        )
    for i in range(3):
        valor = f"{i * longitud / 2:.3f}".rstrip("0").rstrip(".").replace(".", ",")
        d.txt(
            izquierda + i * barra / 2,
            nivel + 5.8,
            valor + (" m" if i == 2 else ""),
            2.8,
            centrar=True,
        )
    return x, y, u, v


def isometrica(d, L, W, riostras=False):
    # Alzado y apoyos simbólicos; la planta conserva la proporción largo/ancho.
    sx = 145 / (L + W)

    def pt(x, y, z):
        return (506 + sx * (x - y), 157 + sx * (0.45 * x + 0.45 * y) - z)

    def seg(a, b, l=0.31, col=TINTA):
        d.trazo([pt(*a), pt(*b)], l, col)

    def cara(coords, fill):
        d.trazo([pt(*p) for p in coords], 0.31, TINTA, fill)

    base = [(0, 0), (L, 0), (L, W), (0, W)]

    def nivel(z):
        return [(x, y, z) for x, y in base]

    cara(nivel(0), "#DEDCD4")
    for a, b in zip(base, base[1:] + base[:1]):
        seg((*a, 0), (*b, 0))
    for x, y in [
        (L * 0.05, W * 0.07),
        (L * 0.95, W * 0.07),
        (L * 0.05, W * 0.93),
        (L * 0.95, W * 0.93),
    ]:
        p, q = pt(x, y, 0), pt(x, y, 41)
        d.trazo(
            [
                (p[0] - 1.3, p[1]),
                (p[0] + 1.3, p[1]),
                (q[0] + 1.3, q[1]),
                (q[0] - 1.3, q[1]),
            ],
            0.28,
            TINTA,
            ACERO,
        )
    if riostras:
        for a, b in [
            ((0.05, 0.93, 1), (0.95, 0.93, 40)),
            ((0.95, 0.93, 1), (0.05, 0.93, 40)),
            ((0.95, 0.07, 1), (0.95, 0.93, 40)),
        ]:
            seg((L * a[0], W * a[1], a[2]), (L * b[0], W * b[1], b[2]), 0.75, GRIS)
    cara(nivel(44), "#DFE6E4")
    for a, b in [(base[1], base[2]), (base[2], base[3])]:
        cara([(*a, 44), (*b, 44), (*b, 40), (*a, 40)], "#B5C2C1")
    for n in range(1, 10):
        seg((L * n / 10, 0, 44), (L * n / 10, W, 44), 0.13, GRIS)
    for n in range(1, 26):
        seg((0, W * n / 26, 44), (L, W * n / 26, 44), 0.13, GRIS)
    for a, b in [(base[0], base[3]), (base[3], base[2]), (base[2], base[1])]:
        for z in (48, 56, 65):
            seg((*a, z), (*b, z), 0.5)
        for s in (0, 0.5, 1):
            x = a[0] + (b[0] - a[0]) * s
            y = a[1] + (b[1] - a[1]) * s
            seg((x, y, 44), (x, y, 65), 0.55)
    d.llamada([pt(L, W, 65), (584, 116), (616, 116)], "B1 / borde libre", "der")
    d.llamada([pt(0, W, 0), (454, 218), (411, 218)], "R1 / base")
    d.rotulo(513, 238, "VISTA ISOMÉTRICA", "SIN ESCALA · DISPOSICIÓN CONCEPTUAL")


def corte_estructura(d, perfiles):
    x = 69
    u = 291
    y = 405
    s = 486
    d.rect(39, y - 1, 30, 5, 0.28, GRIS, "#EEF0EF")
    d.rect(x, y, u - x, 5, 0.48, TINTA, ACERO)
    d.rect(x, y + 5, u - x, 5, 0.42)
    for a in (x + 16, u - 16):
        d.rect(a - 2.5, y + 10, 5, s - y - 13, 0.45, TINTA, ACERO)
        d.rect(a - 7, s - 4, 14, 2.6, 0.38)
        d.rect(a - 12, s - 1, 24, 12, 0.35, TINTA, "#E5E1D8")
    d.rect(u - 3.2, y - 29, 2.4, 29, 0.35, TINTA, ACERO)
    for a, eje in [(x, "A"), (u, "B")]:
        d.trazo([(a, 365), (a, y - 30)], 0.18, GRIS, guion=[4, 1, 1, 1])
        d.burbuja(a, 361, eje)
    d.trazo([(u - 4, y - 29), (u + 3, y - 29)], 0.85)
    d.trazo([(u - 4, y - 15), (u + 3, y - 15)], 0.75)
    d.rect(u - 3.5, y - 4, 7, 4, 0.38, TINTA, ACERO)
    d.trazo([(x - 16, s), (u + 14, s)], 0.32, GRIS)
    d.llamada([(54, y), (45, 391), (27, 391)], "E01")
    d.llamada(
        [(u - 2, y - 24), (310, 377), (375, 377)], "B1  /  Baranda y rodapié", "der"
    )
    d.llamada([(263, y + 5), (309, 413), (375, 413)], "P1  /  Parrilla y viga", "der")
    d.llamada(
        [(u - 16, 448), (315, 438), (375, 438)],
        "S1  /  " + perfiles["pilares"]["designacion"],
        "der",
    )
    d.llamada([(u - 16, s + 7), (314, 484), (375, 484)], "F1  /  Ver CV-02", "der")
    d.rotulo(
        202,
        514,
        "CORTE A–A  /  ENCUENTRO Y ALTURAS",
        "ESQUEMA SIN ESCALA · LEVANTAR NIVELES DE PISO Y TERRENO",
    )


def detalle_borde(d, perfil):
    x = 452
    y = 330
    d.rect(x, y, 101, 4, 0.45, TINTA, ACERO)
    for a in range(5, 98, 5):
        d.trazo([(x + a, y), (x + a + 1, y + 4)], 0.15, GRIS)
    if perfil.get("forma") == "doble_te":
        escala = 21 / perfil["h_mm"]
        ancho = perfil["b_mm"] * escala
        seccion_doble_te(
            d,
            x + 70 - ancho / 2,
            y + 5,
            ancho,
            21,
            perfil["tw_mm"] * escala,
            perfil["tf_mm"] * escala,
        )
    else:
        seccion_doble_te(d, x + 60, y + 5, 20, 21, 4, 2)
    d.rect(x + 92, y - 40, 3.4, 40, 0.4, TINTA, ACERO)
    d.rect(x + 91, y - 9, 5.4, 9, 0.42, TINTA, "#B1BCBA")
    d.llamada([(x + 94, y - 30), (573, 294), (621, 294)], "Poste B1", "der")
    d.llamada([(x + 93, y - 6), (574, 316), (621, 316)], "Rodapié", "der")
    d.llamada([(x + 20, y + 1), (451, 314), (412, 314)], "Parrilla P1")
    d.llamada(
        [(x + 71, y + 20), (572, 353), (621, 353)],
        "V1 / " + perfil["designacion"],
        "der",
    )
    d.rotulo(
        519,
        374,
        "D1  /  BORDE LIBRE Y PARRILLA",
        "SIN ESCALA · VERIFICAR ASIENTO Y FIJACIONES",
    )


def detalle_civil(d):
    x = 406
    u = 616
    y = 148
    d.rect(x, y, u - x, 11, 0.5, TINTA, "#E5E2D9")
    d.rect(x, y + 11, u - x, 11, 0.25, GRIS, "#F5F2EB")
    for n in range(3, 201, 6):
        d.trazo([(x + n, y + 20), (x + n + 4, y + 14)], 0.17, GRIS)
    # Interrupción del radier en el encuentro con el apoyo independiente.
    d.rect(491, y - 2, 31, 24, 0.38, TINTA, BLANCO)
    d.rect(494, y - 1, 25, 24, 0.52, TINTA, "#DCD9D1")
    d.rect(481, y + 23, 52, 13, 0.55, TINTA, "#DCD9D1")
    d.rect(503, y - 35, 6, 32, 0.47, TINTA, ACERO)
    d.rect(499, y - 4, 14, 2.4, 0.4, TINTA, ACERO)
    d.llamada([(506, 121), (520, 107), (603, 107)], "S1  /  Pilar y placa base", "der")
    d.llamada([(490, 151), (463, 127), (407, 127)], "Encuentro a definir")
    d.llamada([(567, 154), (585, 135), (623, 135)], "R1  /  Radier", "der")
    d.llamada([(549, 166), (571, 188), (623, 188)], "Base preparada", "der")
    d.llamada([(497, 179), (473, 199), (406, 199)], "F1  /  Fundación propia")
    d.rotulo(
        517,
        225,
        "CORTE C–C  /  DETALLE LOCAL DEL APOYO",
        "SIN ESCALA · ESPESORES Y SELLO SEGÚN GEOTECNIA",
    )


def tabla(d, x, y, anchos, titulos, filas):
    ancho = sum(anchos)
    alto = 8
    d.rect(x, y, ancho, alto, 0.28, TINTA, BLANCO)
    for i, t in enumerate(titulos):
        d.txt(x + sum(anchos[:i]) + 2, y + 5.4, t, 2.9, "Helvetica-Bold")
    yy = y + alto
    for fila in filas:
        if len(fila) != len(anchos):
            raise ValueError(
                "La cantidad de campos no coincide con las columnas de la tabla."
            )
        lineas = [
            list(d.c.rotulacion.lineas(t, 3.1 * mm, (w - 4) * mm))
            for t, w in zip(fila, anchos)
        ]
        h = max(9, 4.3 * max(map(len, lineas)) + 4)
        d.rect(x, yy, ancho, h, 0.18, GRIS)
        for i, ls in enumerate(lineas):
            xx = x + sum(anchos[:i])
            if i:
                d.trazo([(xx, yy), (xx, yy + h)], 0.17, GRIS)
            for j, t in enumerate(ls):
                d.txt(xx + 2, yy + 5.3 + 4.3 * j, t, 3.1)
        yy += h
    return yy


def lateral(d, base, f, pl, h):
    ctx = pl["contexto"]
    x = 647
    w = 171
    d.encabezado(x, 45, w, "UBICACIÓN DEL ÁREA DE INTERVENCIÓN")
    if ctx.get("mapa"):
        d.imagen(base, ctx["mapa"], x, 53, w, 126)
        d.txt(
            x,
            186,
            ctx.get("leyenda_mapa", "SECTOR DE LA PROPUESTA"),
            3,
            "Helvetica-Bold",
            COTA,
        )
    else:
        d.txt(x, 113, "Imagen de ubicación pendiente", 3.5)
    y = d.parrafo(x, 193, w, ctx["pie_mapa"])
    y += 12
    d.encabezado(x, y, w, "NOTAS DE " + h["disciplina"].upper())
    y += 12
    for i, n in enumerate(h["notas_disciplina"], 1):
        d.txt(x, y, str(i).zfill(2), 3.2, "Helvetica-Bold")
        y = d.parrafo(x + 10, y, w - 11, n, 3.2) + 4
    y += 7
    d.encabezado(x, y, w, "SUPUESTOS Y VERIFICACIONES PENDIENTES")
    y = tabla(d, x, y + 7, [27, 144], ["REF.", "VERIFICACIÓN"], h["verificaciones"])
    y += 13
    d.encabezado(x, y, w, "REFERENCIAS GRÁFICAS")
    for j, (color, ancho, guion, txt) in enumerate(
        [
            (TINTA, 0.60, None, "Elemento proyectado"),
            (GRIS, 0.24, [2, 1], "Proyección u objeto por verificar"),
            (COTA, 0.25, None, "Cota, corte o llamada de detalle"),
        ]
    ):
        yy = y + 10 + 8 * j
        d.trazo([(x, yy), (x + 24, yy)], ancho, color, guion=guion)
        d.txt(x + 29, yy + 1, txt, 3)
    if yy > 535:
        raise ValueError("Notas fuera de la franja disponible")


def emitir_hoja(c, base, f, h, numero, estilo):
    pl = f["plano"]
    d = Hoja(c, estilo["hoja_mm"][1])
    marco(d, f, pl, h, numero)
    medidas = f["medidas"]
    el = next(e for e in f["elementos"] if e["id"] == h["elemento"])
    dimensiones = [medidas[el[k]] for k in ("largo", "ancho")]
    if any(m["unidad"] != "m" for m in dimensiones):
        raise ValueError("Expresar las dimensiones de la huella en metros.")
    if h["disciplina"] not in ("estructuras", "civil") or h["escala_planta"] <= 0:
        raise ValueError("Revisar la disciplina y la escala de la hoja de plataforma.")
    L, W = (m["valor"] for m in dimensiones)
    civil = h["disciplina"] == "civil"
    x, y, u, v = planta(
        d,
        L,
        W,
        1000 / h["escala_planta"],
        civil,
        pl.get("grating", "ARS-5"),
        f["perfiles_estructura"],
    )
    lateral(d, base, f, pl, h)
    if not civil:
        d.llamada(
            [
                (u - 1, y + (v - y) * 0.54),
                (u + 9, y + (v - y) * 0.54 - 9),
                (u + 29, y + (v - y) * 0.54 - 9),
            ],
            "D1",
        )
        isometrica(d, L, W, h.get("mostrar_riostras", False))
        corte_estructura(d, f["perfiles_estructura"])
        detalle_borde(d, f["perfiles_estructura"]["bordes"])
        d.encabezado(406, 404, 218, "IDENTIFICACIÓN DE ELEMENTOS")
        tabla(
            d,
            406,
            412,
            [20, 72, 126],
            ["ID", "ELEMENTO", "CRITERIO DE REVISIÓN"],
            h["partidas"],
        )
    else:
        detalle_civil(d)
        d.encabezado(404, 252, 221, "INTERFERENCIAS OBSERVADAS EN F01")
        for idx, item in enumerate(h["fotos_interferencias"]):
            xx = 404 + idx * 114
            d.imagen(base, item["archivo"], xx, 263, 104, 76)
            d.txt(xx, 347, item["id"], 3.3, "Helvetica-Bold", COTA)
            d.parrafo(xx, 354, 105, item["nota"], 3.2)
        d.encabezado(38, 358, 337, "CUADRO DE VÉRTICES  /  SISTEMA LOCAL")
        tabla(
            d,
            38,
            366,
            [38, 64, 64, 171],
            ["PUNTO", "X LOCAL (mm)", "Y LOCAL (mm)", "REFERENCIA EN PLANTA"],
            [
                ("V1", "0", "0", "Origen de referencia · esquina 1/A"),
                ("V2", round(1000 * L), "0", "Extremo de empalme · esquina 2/A"),
                ("V3", round(1000 * L), round(1000 * W), "Borde libre · esquina 2/B"),
                ("V4", "0", round(1000 * W), "Borde libre · esquina 1/B"),
            ],
        )
        d.parrafo(
            38,
            423,
            331,
            "X crece de 1 a 2. Y crece de A a B. Coordenadas relativas a la huella propuesta. El replanteo requiere topografía y amarre al sistema de la faena.",
            3.1,
        )
        d.encabezado(38, 453, 337, "CUBICACIÓN GEOMÉTRICA REFERENCIAL")
        tabla(
            d,
            38,
            461,
            [106, 84, 147],
            ["PARTIDA", "CANTIDAD", "BASE"],
            [
                (
                    "Superficie de radier",
                    f"{L * W:.2f} m²".replace(".", ","),
                    "Largo × ancho de la huella",
                ),
                (
                    "Perímetro geométrico",
                    f"{2 * (L + W):.2f} m".replace(".", ","),
                    "Cuatro lados del rectángulo",
                ),
                (
                    "Hormigón bruto de radier",
                    f"{L * W:.2f} × e m³".replace(".", ","),
                    "e en metros. Descontar reservas para el volumen neto.",
                ),
            ],
        )
        d.encabezado(404, 394, 221, "INTERFAZ CIVIL–ESTRUCTURAL")
        tabla(
            d, 404, 402, [22, 199], ["REF.", "ALCANCE DE LA DEFINICIÓN"], h["partidas"]
        )
