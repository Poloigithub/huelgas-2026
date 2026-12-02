"""Presentación 16:9 en PDF (una diapositiva por página) con matplotlib.
Fondo blanco, texto negro y bermellón #e8401a. Cada diapositiva: titular, un gráfico y la fuente."""
import json, os, sys, textwrap
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from indicadores import BASE

ROJO, NEGRO, GRIS = "#e8401a", "#1a1a1a", "#6b6b6b"
plt.rcParams["font.family"] = "Arial"
INF = os.path.join(BASE, "informe")
G = {g["id"]: g for g in json.load(open(os.path.join(INF, "graficos.json")))}
W, H = 13.333, 7.5

SECUENCIA = [
    ("1 · Evolución general", "g01_jornadas_1982_2026"),
    ("1 · Evolución general", "g02_huelgas_1982_2026"),
    ("1 · Evolución general", "g03_ss_participantes_2012_2026"),
    ("1 · Evolución general", "g35_tasa_total_2012_2026"),
    ("Metodología", "g05_dos_fuentes_2012_2025"),
    ("2 · Quién hace huelga", "g32_perfil_tipo_2026"),
    ("2 · Quién hace huelga", "g33_propension_2026"),
    ("2 · Quién hace huelga", "g29_perfil_evolucion_2018_2026"),
    ("2 · Quién hace huelga", "g30_actividad_ss_2019_2026"),
    ("2 · Quién hace huelga", "g37_tasa_actividad_2019_2026"),
    ("2 · Quién hace huelga", "g36_jovenes_tasas_por_sexo_2018_2026"),
    ("3 · Sectores", "g11_industria_servicios_2000_2026"),
    ("3 · Sectores", "g40_sector_tasas_descomposicion"),
    ("4 · Convocantes", "g15_comites_2000_2025"),
    ("4 · Convocantes", "g14_convocantes_2000_2025"),
    ("5 · Motivos y ámbito", "g16_motivos_2000_2026"),
    ("5 · Motivos y ámbito", "g17_publico_2000_2026"),
    ("5 · Motivos y ámbito", "g20_acuerdo_2000_2025"),
    ("6 · Territorio", "g21_ccaa_tasa_2026"),
    ("6 · Castellón", "g23_castellon_huelgas_2000_2026"),
    ("6 · Castellón", "g38_castellon_tasa_2019_2026"),
    ("6 · Castellón", "g26_provincias_tasa_2026"),
]


def base(fig, seccion, num):
    fig.add_artist(plt.Rectangle((0.045, 0.935), 0.05, 0.008, color=ROJO, transform=fig.transFigure))
    fig.text(0.105, 0.939, seccion.upper(), fontsize=11, color=ROJO, fontweight="bold", va="center")
    fig.text(0.955, 0.035, str(num), fontsize=10, color=GRIS, ha="right")


def diapo_grafico(pdf, seccion, gid, num):
    g = G[gid]
    fig = plt.figure(figsize=(W, H))
    base(fig, seccion, num)
    tit = textwrap.fill(g["titular"], 80)
    lineas = tit.count("\n") + 1
    fig.text(0.045, 0.90, tit, fontsize=22, fontweight="bold", color=NEGRO, va="top", linespacing=1.12)
    top = 0.90 - 0.066 * lineas - 0.01
    img = plt.imread(os.path.join(INF, g["png"]))
    h_disp = top - 0.085
    asp = img.shape[1] / img.shape[0]
    h_in = h_disp * H
    w_in = min(h_in * asp, W * 0.94)
    h_in = w_in / asp
    left = (W - w_in) / 2 / W
    ax = fig.add_axes([left, top - h_in / H, w_in / W, h_in / H])
    ax.imshow(img, interpolation="lanczos")
    ax.axis("off")
    fuente = g["fuente"] + (" " + g["nota"] if g["nota"] else "")
    fig.text(0.045, 0.035, textwrap.fill(fuente, 190), fontsize=8.5, color=GRIS, va="bottom", linespacing=1.3)
    pdf.savefig(fig)
    plt.close(fig)


def diapo_texto(pdf, seccion, titular, puntos, num, nota=""):
    fig = plt.figure(figsize=(W, H))
    base(fig, seccion, num)
    fig.text(0.045, 0.90, textwrap.fill(titular, 60), fontsize=28, fontweight="bold", color=NEGRO, va="top")
    y = 0.80
    for i, (neg, txt) in enumerate(puntos, 1):
        fig.text(0.045, y, f"{i}", fontsize=18, color=ROJO, fontweight="bold", va="top")
        fig.text(0.085, y, neg, fontsize=15, color=NEGRO, fontweight="bold", va="top")
        cuerpo = textwrap.fill(txt, 135)
        fig.text(0.085, y - 0.04, cuerpo, fontsize=12.5, color="#333333", va="top", linespacing=1.3)
        y -= 0.048 + 0.029 * (cuerpo.count("\n") + 1) + 0.012
    if nota:
        fig.text(0.045, 0.035, nota, fontsize=8.5, color=GRIS)
    pdf.savefig(fig)
    plt.close(fig)


with PdfPages(os.path.join(INF, "informe-huelgas.pdf")) as pdf:
    # portada
    fig = plt.figure(figsize=(W, H))
    fig.add_artist(plt.Rectangle((0.045, 0.62), 0.09, 0.012, color=ROJO, transform=fig.transFigure))
    fig.text(0.045, 0.56, "Quién hace huelga en España", fontsize=44, fontweight="bold", color=NEGRO, va="top")
    fig.text(0.045, 0.45, "y cómo ha cambiado entre 1982 y 2026", fontsize=30, color=ROJO, va="top")
    fig.text(0.045, 0.30, "Estadística de Huelgas y Cierres Patronales del Ministerio de Trabajo y Economía Social",
             fontsize=15, color=NEGRO)
    fig.text(0.045, 0.25, "Datos descargados el 1 de diciembre de 2026 · 2026 provisional: conflictos hasta agosto y "
             "afiliados en huelga hasta octubre", fontsize=12, color=GRIS)
    pdf.savefig(fig); plt.close(fig)
    num = 2
    for sec, gid in SECUENCIA:
        diapo_grafico(pdf, sec, gid, num); num += 1
    diapo_texto(pdf, "7 · Conclusiones", "Seis cambios en cuarenta años de huelgas", [
        ("Menos huelgas, más jornadas.", "Se ha pasado de más de 1.000 huelgas al año hasta 1993 a 490–900 desde 2014, pero las jornadas "
         "de huelga ordinaria baten récord en 2026 (1.375.596 hasta octubre, un 81 % más que en 2012)."),
        ("Mujer, de 30 a 49 años, de la educación o la sanidad.", "Las mujeres son el 61,6 % de los participantes (49,1 % de los afiliados). Edad y contrato apenas "
         "cambian; cambia la actividad (educación, sanidad y servicios sociales: del 26 % en 2019 al 64 % en 2026). Los menores de 25 hacen de 2 a 7 veces menos huelga."),
        ("Del taller al servicio público, sobre todo por el empleo.", "La industria pasa del 52 % de los huelguistas (1991–1995) al 24 % (2021–2026), pero 28 de los 36 puntos "
         "que ganan los servicios se deben al crecimiento de su empleo: por afiliado, la industria sigue haciendo el doble de huelga. En 2021–2025, con la Seguridad Social, los servicios ya casi la igualan."),
        ("Comités frente a sindicatos.", "Los comités convocan el 41 % de las huelgas pero reúnen el 10 % de los participantes; CCOO y UGT están en "
         "las huelgas grandes; ELA ya convoca entre el 12 % y el 23 % de las huelgas cada año desde 2017."),
        ("Más convenio, más duración y menos acuerdos.", "La negociación colectiva motiva el 43–54 % de las huelgas desde 2022 y solo el 22 % "
         "termina con acuerdo (40 % en la década de 2000)."),
        ("El mapa sigue siendo vasco; Castellón da un salto.", "El País Vasco reúne el 28 % de las huelgas (2016–2025). En 2026 Castellón es la tercera "
         "provincia por intensidad (188,9 jornadas por 1.000 afiliados), tras Álava y Gipuzkoa, con 41.999 jornadas: seis veces las de 2024."),
    ], num, "Fuente: MITES, Estadística de Huelgas y Cierres Patronales. Elaboración propia."); num += 1
    diapo_texto(pdf, "Limitaciones", "Cómo leer estos datos", [
        ("Dos fuentes que no se mezclan.", "Conflictos (autoridades laborales) y afiliados en huelga (Seguridad Social) no cuadran entre sí: "
         "cada indicador se compara solo dentro de su fuente."),
        ("Huelgas generales.", "Conflictos las incluye en 2000–2013, salvo el 29-S de 2010 y el 29-M y el 14-N de 2012. Desde 2017 excluye "
         "también las huelgas de sector estatales. La Seguridad Social sí las recoge todas."),
        ("Saltos de serie.", "Cuestionario nuevo en 2014. CNAE-93, CNAE-2009 y CNAE 2025 empalmadas por división (85 y 86–88). "
         "CGT y CIG solo desde 2014. El perfil por sexo y edad empieza en 2019, la provincia en 2022 y las tasas por 1.000 afiliados en 2026."),
        ("2026 es provisional.", "Conflictos hasta agosto, sin convocantes, duración ni resultado; Seguridad Social hasta octubre. Las cifras "
         "se revisan cada mes."),
        ("Participantes no son personas; tasas calculadas.", "Quien hace varias huelgas cuenta varias veces. Las tasas de 2012–2025 se calculan con la "
         "afiliación del banco de series (en 2026 reproducen las oficiales con error < 0,1 %); la afiliación por edad solo existe en tramos 16–24, 25–54 y 55+."),
    ], num, "Detalle completo en informe-huelgas.md."); num += 1
print(num - 1, "diapositivas")
