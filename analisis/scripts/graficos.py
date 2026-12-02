"""Genera los gráficos PNG en ./informe/graficos y un índice graficos.json
(titular, fichero, fuente) que usan el informe y la presentación."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import numpy as np
from indicadores import cargar, BASE

OUT = os.path.join(BASE, "informe", "graficos")
os.makedirs(OUT, exist_ok=True)

ROJO = "#e8401a"
NEGRO = "#1a1a1a"
GRIS = "#767676"
GRIS_C = "#c8c8c8"
TINTA2 = "#555555"
plt.rcParams.update({
    "font.family": "Arial", "font.size": 13, "axes.edgecolor": "#999999", "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": "#e6e6e6", "grid.linewidth": 0.8, "xtick.color": TINTA2, "ytick.color": TINTA2,
    "xtick.labelsize": 12, "ytick.labelsize": 12, "axes.labelcolor": TINTA2, "legend.frameon": False,
    "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
})
FUENTE_C = "Fuente: MITES, Estadística de Huelgas y Cierres Patronales (conflictos desarrollados)."
FUENTE_S = "Fuente: MITES, Estadística de Huelgas y Cierres Patronales (afiliados a la Seguridad Social en huelga)."
INDICE = []
d = cargar()


def nuevo(w=12, h=5.4):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.subplots_adjust(left=0.08, right=0.88, top=0.95, bottom=0.12)
    return fig, ax


HITOS = [(1994.38, "Reforma\nlaboral 1994"), (2002.39, "RDL\n5/2002"), (2010.71, "Reforma\nlaboral 2010"),
         (2012.11, "Reforma\nlaboral 2012"), (2020.2, "Estado de\nalarma"), (2021.99, "Reforma\nlaboral 2021")]
FUENTE_HITOS = " Hitos: fecha de la norma en el BOE (BOE-A-1994-11610, BOE-A-2002-10097, BOE-A-2010-14301, BOE-A-2012-2076, BOE-A-2020-3692, BOE-A-2021-21788); se marcan como referencia temporal, no como causa."


def hitos(ax, desde, hasta, alto=0.985):
    """Líneas verticales punteadas con la fecha de normas clave (verificadas en el BOE)."""
    tr_ = ax.get_xaxis_transform()
    prev, nivel = None, 0
    for x_, t_ in HITOS:
        if desde <= x_ <= hasta:
            # escalona las etiquetas de hitos próximos para que no se pisen
            nivel = (nivel + 1) % 2 if prev is not None and x_ - prev < 3.5 else 0
            prev = x_
            ax.axvline(x_, color="#9a9a9a", lw=0.9, ls=":", zorder=0)
            ax.text(x_ + 0.15, alto - 0.085 * nivel, t_, transform=tr_, fontsize=8.5, color=TINTA2, va="top", ha="left", linespacing=1.0,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.85))
    ax.figure._hitos = True


def guardar(fig, nombre, titular, fuente, nota=""):
    if getattr(fig, "_hitos", False):
        fuente = fuente + FUENTE_HITOS
    fig.savefig(os.path.join(OUT, nombre + ".png"), dpi=170)
    plt.close(fig)
    INDICE[:] = [g for g in INDICE if g["id"] != nombre]
    INDICE.append({"id": nombre, "png": f"graficos/{nombre}.png", "titular": titular, "fuente": fuente, "nota": nota})


def etiqueta_fin(ax, x, y, txt, color, dy=0, peso="bold"):
    ax.annotate(txt, (x, y), xytext=(8, dy), textcoords="offset points", va="center",
                color=NEGRO if color in (GRIS, GRIS_C) else color, fontsize=12, fontweight=peso)


def miles(x, _=None):
    return f"{x:,.0f}".replace(",", ".")


def pct(x, _=None):
    return f"{x:.0f} %"


def es(n, dec=0):
    s = f"{n:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def linea(ax, x, y, color, txt=None, lw=2.2, ms=0, dy=0, ls="-"):
    ax.plot(x, y, color=color, lw=lw, marker="o" if ms else None, ms=ms, ls=ls,
            markeredgecolor="white", markeredgewidth=1.5)
    if txt:
        xs = [a for a, b in zip(x, y) if b == b]
        ys = [b for b in y if b == b]
        etiqueta_fin(ax, xs[-1], ys[-1], txt, color, dy)


ev, kc, ks, ss, kp = d["evol"], d["kconf"], d["ksect"], d["ss"], d["kperfil"]

# ------------------------------------------------------------------ 1. jornadas 1982-2026
fig, ax = nuevo()
x = ev.index.values
ordi = ev.jornadas_ord.values / 1e6
gen = ev.jornadas_gen.fillna(0).values / 1e6
cols = [NEGRO] * (len(x) - 1) + [GRIS]
ax.bar(x, ordi, color=cols, width=0.72, edgecolor="white", linewidth=1)
ax.bar(x, gen, bottom=ordi, color=ROJO, width=0.72, edgecolor="white", linewidth=1)
for y_, t in ((1988, "14-D"), (1992, "28-M"), (1994, "27-E"), (2002, "20-J")):
    ax.annotate(t, (y_, ev.loc[y_, "jornadas"] / 1e6), xytext=(0, 6), textcoords="offset points",
                ha="center", color=ROJO, fontsize=12, fontweight="bold")
ax.annotate("2010 y 2012: las huelgas\ngenerales estatales\nno están incluidas", (2011, 1.4), xytext=(2005.5, 7.2),
            fontsize=11, color=TINTA2, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.annotate("Desde 2017 se excluyen\ngenerales y huelgas\nde sector estatales", (2017, 0.7), xytext=(2014.5, 4.6),
            fontsize=11, color=TINTA2, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
ax.text(2026, ev.loc[2026, "jornadas"] / 1e6 + 0.2, "2026\nene–ago", ha="center", fontsize=10, color=TINTA2)
ax.set_ylabel("Millones de jornadas no trabajadas")
ax.set_xlim(1981, 2027.5)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=NEGRO), plt.Rectangle((0, 0), 1, 1, color=ROJO)],
          labels=["Huelgas ordinarias", "Huelgas generales"], loc="upper right", bbox_to_anchor=(1.0, 0.66))
hitos(ax, 1982, 2026)
guardar(fig, "g01_jornadas_1982_2026",
        "Los grandes picos los marcan las huelgas generales; desde 2005 ningún año llega a 1,6 millones de jornadas",
        "Fuente: MITES, banco de series (1982–1999) y monografías anuales (2000–2025); mensual de agosto de 2026 (provisional). Conflictos desarrollados.",
        "Las huelgas generales solo se separan desde 1986. Hasta 1985 todo figura como ordinario.")

# ------------------------------------------------------------------ 2. número de huelgas
fig, ax = nuevo()
linea(ax, x[:-1], ev.huelgas.values[:-1], NEGRO, ms=5)
ax.plot([2026], [ev.loc[2026, "huelgas"]], "o", color=GRIS, ms=7)
ax.annotate("2026\nene–ago:\n489", (2026, ev.loc[2026, "huelgas"]), xytext=(0, 14), textcoords="offset points",
            ha="center", fontsize=10.5, color=TINTA2)
for y_ in (1991, 2009, 2020):
    ax.annotate(f"{y_}: {es(ev.loc[y_, 'huelgas'])}", (y_, ev.loc[y_, "huelgas"]), xytext=(0, 12 if y_ != 2020 else -20),
                textcoords="offset points", ha="center", fontsize=12, color=ROJO if y_ == 2020 else NEGRO, fontweight="bold")
ax.set_ylim(0, 1750)
ax.set_ylabel("Huelgas desarrolladas")
ax.yaxis.set_major_formatter(mt.FuncFormatter(miles))
hitos(ax, 1982, 2026)
guardar(fig, "g02_huelgas_1982_2026",
        "Se convocan menos huelgas: más de 1.000 al año hasta 1993 y entre 490 y 900 desde 2014",
        "Fuente: MITES, banco de series (1982–1999) y monografías anuales (2000–2025); mensual de agosto de 2026. Conflictos desarrollados.")

# ------------------------------------------------------------------ 3. SS participantes ordinarias + generales
fig, ax = nuevo()
xs = ss.index.values
ax.bar(xs, ss.part_total / 1e3, color=NEGRO, width=0.7, edgecolor="white")
ax.bar(xs, ss.gen_part / 1e3, bottom=ss.part_total / 1e3, color=ROJO, width=0.7, edgecolor="white")
tot = ss.part_con_gen / 1e3
for y_, t in ((2012, "29-M y 14-N"), (2018, "8-M"), (2019, "8-M"), (2025, "15-O Palestina"), (2026, "17-M Euskadi\ny Navarra")):
    ax.annotate(t, (y_, tot[y_]), xytext=(0, 5), textcoords="offset points", ha="center", va="bottom",
                fontsize=11, color=ROJO, fontweight="bold")
ax.set_ylim(0, 1650)
ax.yaxis.set_major_formatter(mt.FuncFormatter(miles))
ax.set_ylabel("Miles de participantes")
ax.text(2026, -95, "ene–oct", ha="center", fontsize=10, color=TINTA2)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=NEGRO), plt.Rectangle((0, 0), 1, 1, color=ROJO)],
          labels=["Huelgas ordinarias", "Huelgas generales"], loc="upper right")
guardar(fig, "g03_ss_participantes_2012_2026",
        "En diez meses, las huelgas ordinarias de 2026 ya suman 520.707 participantes, el máximo desde 2012",
        FUENTE_S + " 2026: enero–octubre, provisional.",
        "Los participantes se cuentan una vez por huelga: una persona que para en dos huelgas cuenta dos veces.")

# ------------------------------------------------------------------ 4. SS jornadas ordinarias
fig, ax = nuevo()
v = ss.jorn_total / 1e3
ax.bar(xs, v, color=[NEGRO] * (len(xs) - 1) + [ROJO], width=0.7, edgecolor="white")
for y_ in xs:
    ax.annotate(es(ss.loc[y_, "jorn_total"] / 1e3), (y_, v[y_]), xytext=(0, 4), textcoords="offset points",
                ha="center", fontsize=10.5, color=ROJO if y_ == 2026 else TINTA2)
ax.yaxis.set_major_formatter(mt.FuncFormatter(miles))
ax.set_ylabel("Miles de jornadas no trabajadas")
ax.text(2026, -80, "ene–oct", ha="center", fontsize=10, color=TINTA2)
hitos(ax, 2012, 2026)
guardar(fig, "g04_ss_jornadas_ordinarias_2012_2026",
        "Entre enero y octubre, 2026 ya supera en un 81 % las jornadas de huelga ordinaria de 2012, el anterior máximo",
        FUENTE_S + " Solo huelgas ordinarias. 2026: enero–octubre, provisional.")

# ------------------------------------------------------------------ 5. dos fuentes
fig, ax = nuevo()
yy = list(range(2012, 2026))
cpart = (ev.loc[2012:2025, "participantes_ord"] / 1e3).values
spart = (ss.loc[2012:2025, "part_total"] / 1e3).values
linea(ax, yy, cpart, NEGRO, "Conflictos\n(autoridades laborales)", ms=5, dy=-16)
linea(ax, yy, spart, ROJO, "Afiliados\n(Seguridad Social)", ms=5, dy=16)
ax.yaxis.set_major_formatter(mt.FuncFormatter(miles))
ax.set_ylabel("Miles de participantes en huelgas ordinarias")
ax.set_xlim(2011.5, 2029.5)
ax.set_ylim(0, 500)
fig.subplots_adjust(right=0.80)
guardar(fig, "g05_dos_fuentes_2012_2025",
        "Las dos estadísticas no coinciden ni en nivel ni en tendencia: hay que leer cada una por separado",
        "Fuente: MITES. Conflictos desarrollados (sin huelgas generales) y afiliados a la Seguridad Social (huelgas ordinarias).",
        "Conflictos cuenta lo que comunican las autoridades laborales; la Seguridad Social, a quien cotiza como huelguista. Desde 2017 Conflictos no recoge las huelgas de sector de ámbito estatal.")

# ------------------------------------------------------------------ 6. mujeres
tas = d["tasas"].set_index("categoria")
fig, ax = nuevo()
yy = kp.index.values
linea(ax, yy, kp.pct_mujeres.values, ROJO, f"Huelguistas: {es(kp.loc[2026, 'pct_mujeres'], 1)} %", ms=7)
ax.axhline(tas.loc["Mujeres", "pct_entre_afiliados"], color=NEGRO, ls="--", lw=1.4)
ax.text(2019, tas.loc["Mujeres", "pct_entre_afiliados"] - 2.4,
        f"Mujeres entre las personas afiliadas (2026): {es(tas.loc['Mujeres', 'pct_entre_afiliados'], 1)} %", fontsize=12, color=NEGRO)
for y_ in (2019, 2023):
    ax.annotate(f"{es(kp.loc[y_, 'pct_mujeres'], 1)} %", (y_, kp.loc[y_, "pct_mujeres"]), xytext=(0, 10),
                textcoords="offset points", ha="center", fontsize=12, color=ROJO)
ax.annotate("(8-M)", (2019, kp.loc[2019, "pct_mujeres"]), xytext=(34, 10), textcoords="offset points", ha="center", fontsize=11, color=TINTA2)
ax.set_ylim(40, 70)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylabel("% de mujeres entre los participantes")
ax.set_xlim(2018.6, 2027.6)
guardar(fig, "g06_mujeres_2019_2026",
        "Las mujeres son mayoría en la huelga y están por encima de su peso entre las personas afiliadas",
        FUENTE_S + " Incluye huelgas generales. 2026: enero–octubre.",
        "Peso entre afiliados deducido como jornadas / (jornadas por 1.000 afiliados) × 1.000 (hoja HUE-SS-5). Solo existe para 2026.")

# ------------------------------------------------------------------ 7. edad
grupos = ["16_a_19", "20_a_24", "25_a_29", "30_a_34", "35_a_39", "40_a_44", "45_a_49", "50_a_54", "55_a_59", "60_a_64", "65_y_mas"]
etq = ["16–19", "20–24", "25–29", "30–34", "35–39", "40–44", "45–49", "50–54", "55–59", "60–64", "65+"]
af = tas[tas.grupo == "EDAD"].pct_entre_afiliados.values
fig, ax = nuevo()
xi = np.arange(len(grupos))
ax.plot(xi, [kp.loc[2019, "pct_edad_" + g] for g in grupos], color=GRIS_C, lw=2.2, marker="o", ms=6, markeredgecolor="white")
ax.plot(xi, [kp.loc[2022, "pct_edad_" + g] for g in grupos], color=GRIS, lw=2.2, marker="o", ms=6, markeredgecolor="white")
ax.plot(xi, [kp.loc[2026, "pct_edad_" + g] for g in grupos], color=ROJO, lw=2.6, marker="o", ms=7, markeredgecolor="white")
ax.plot(xi, af, color=NEGRO, lw=1.6, ls="--")
ax.set_xticks(xi, etq)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylabel("% de participantes")
ax.set_xlabel("Edad")
ax.legend(["Huelguistas 2019", "Huelguistas 2022", "Huelguistas 2026", "Afiliados 2026"], loc="upper right")
guardar(fig, "g07_edad_2019_2026",
        "La huelga se concentra entre los 30 y los 49 años; los menores de 30 están infrarrepresentados",
        FUENTE_S + " Incluye huelgas generales. 2026: enero–octubre.")

# ------------------------------------------------------------------ 8. extranjeros
fig, ax = nuevo()
linea(ax, yy, kp.pct_extranjeros.values, ROJO, f"Huelguistas: {es(kp.loc[2026, 'pct_extranjeros'], 1)} %", ms=7)
ax.axhline(tas.loc["Extranjeros", "pct_entre_afiliados"], color=NEGRO, ls="--", lw=1.4)
ax.text(2019, tas.loc["Extranjeros", "pct_entre_afiliados"] + 0.5,
        f"Extranjeros entre las personas afiliadas (2026): {es(tas.loc['Extranjeros', 'pct_entre_afiliados'], 1)} %", fontsize=12)
ax.set_ylim(0, 20)
ax.set_xlim(2018.6, 2027.6)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylabel("% de extranjeros entre los participantes")
guardar(fig, "g08_extranjeros_2019_2026",
        "Uno de cada ocho huelguistas es extranjero, cifra estable y algo por debajo de su peso en la afiliación",
        FUENTE_S + " Incluye huelgas generales. 2026: enero–octubre.")

# ------------------------------------------------------------------ 9. contrato 2026 vs afiliados
cats = [("Indefinido Tiempo Completo", "indef_completa", "Indefinido, completa"),
        ("Indefinido Tiempo Parcial", "indef_parcial", "Indefinido, parcial"),
        ("Fijos Discontinuos", "fijo_discontinuo", "Fijo discontinuo"),
        ("Temporal Tiempo Completo", "temp_completa", "Temporal, completa"),
        ("Temporal Tiempo Parcial", "temp_parcial", "Temporal, parcial"),
        ("Otros (1)", "otros", "Otros")]
fig, ax = nuevo()
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
yi = np.arange(len(cats))[::-1]
hv = [kp.loc[2026, "pct_" + c[1]] for c in cats]
av = [tas.loc[c[0], "pct_entre_afiliados"] for c in cats]
ax.barh(yi + 0.19, hv, height=0.36, color=ROJO, label="Huelguistas 2026")
ax.barh(yi - 0.19, av, height=0.36, color=GRIS, label="Afiliados 2026")
for i, (h_, a_) in enumerate(zip(hv, av)):
    ax.text(h_ + 0.8, yi[i] + 0.19, f"{es(h_, 1)} %", va="center", fontsize=11.5, color=NEGRO)
    ax.text(a_ + 0.8, yi[i] - 0.19, f"{es(a_, 1)} %", va="center", fontsize=11.5, color=TINTA2)
ax.set_yticks(yi, [c[2] for c in cats])
ax.xaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.legend(loc="lower right")
fig.subplots_adjust(left=0.18)
guardar(fig, "g09_contrato_2026",
        "Hacen huelga sobre todo los contratos a jornada completa; el temporal a jornada completa casi dobla su peso",
        FUENTE_S + " Enero–octubre de 2026, incluye huelgas generales. Peso entre afiliados deducido de la tasa por 1.000 afiliados (HUE-SS-5).")

# ------------------------------------------------------------------ 10. temporales en huelgas ordinarias
fig, ax = nuevo()
linea(ax, xs, ss.pct_temporal_ord.values, ROJO, f"{es(ss.loc[2026, 'pct_temporal_ord'], 1)} % en 2026", ms=6)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 35)
ax.set_xlim(2011.5, 2028)
ax.set_ylabel("% de temporales entre los participantes")
for y_ in (2013, 2020, 2024):
    ax.annotate(f"{es(ss.loc[y_, 'pct_temporal_ord'], 1)} %", (y_, ss.loc[y_, "pct_temporal_ord"]), xytext=(0, 10),
                textcoords="offset points", ha="center", fontsize=11.5, color=NEGRO)
hitos(ax, 2012, 2026)
guardar(fig, "g10_temporales_2012_2026",
        "El peso de los temporales en la huelga oscila entre el 8 % y el 29 % según qué sectores paren cada año",
        FUENTE_S + " Huelgas ordinarias (HUE-SS-E1). Temporal = contratos temporales a jornada completa o parcial.")

# ------------------------------------------------------------------ 11. industria vs servicios
fig, ax = nuevo()
yc = ks.index.values
linea(ax, yc, ks.pct_part_servicios.values, ROJO, "Servicios", ms=5)
linea(ax, yc, ks.pct_part_industria.values, NEGRO, "Industria", ms=5)
linea(ax, yc, ks.pct_part_construccion.values, GRIS_C, "Construcción", ms=0, lw=1.6)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 100)
ax.set_xlim(1999.5, 2029)
ax.set_ylabel("% de participantes (huelgas ordinarias)")
fig.subplots_adjust(right=0.84)
med = lambda a, b, col: ks.loc[a:b, col].mean()
guardar(fig, "g11_industria_servicios_2000_2026",
        f"Los servicios aportan ya dos de cada tres huelguistas: del {es(med(2000, 2009, 'pct_part_servicios'))} % en 2000–2009 al {es(med(2016, 2025, 'pct_part_servicios'))} % en 2016–2025",
        FUENTE_C + " % sobre participantes en huelgas ordinarias. 2026: enero–agosto.",
        "CNAE-93 hasta 2008, CNAE-2009 de 2009 a 2025 y CNAE 2025 en 2026 (los grandes sectores son comparables).")

# ------------------------------------------------------------------ 12. educación y sanidad (SS)
es_ = d["ss_edsan"]
fig, ax = nuevo()
linea(ax, es_.index.values, es_.pct_educacion.values, ROJO, f"Educación: {es(es_.loc[2026, 'pct_educacion'])} %", ms=7)
linea(ax, es_.index.values, es_.pct_sanidad.values, NEGRO, f"Sanidad y servicios\nsociales: {es(es_.loc[2026, 'pct_sanidad'])} %", ms=7)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 50)
ax.set_xlim(2018.6, 2028.2)
ax.set_ylabel("% de participantes")
ax.annotate("2025: 133.939 participantes\nen actividades sanitarias (div. 86)", (2025, es_.loc[2025, "pct_sanidad"]), xytext=(2022.3, 40),
            fontsize=11, color=TINTA2, arrowprops=dict(arrowstyle="-", color=GRIS, lw=0.8))
fig.subplots_adjust(right=0.82)
guardar(fig, "g12_educacion_sanidad_ss_2019_2026",
        "Casi la mitad de quienes hicieron huelga en 2026 trabaja en la educación; con la sanidad suman el 64 %",
        FUENTE_S + " Incluye huelgas generales. Educación = división 85; sanidad y servicios sociales = divisiones 86 a 88. 2026: enero–octubre.")

# ------------------------------------------------------------------ 13. educación y sanidad (conflictos)
fig, ax = nuevo()
linea(ax, yc, ks.pct_part_educacion.values, ROJO, "Educación", ms=5, dy=12)
linea(ax, yc, ks.pct_part_sanidad.values, NEGRO, "Sanidad y\nservicios sociales", ms=5, dy=-14)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 70)
ax.set_xlim(1999.5, 2029.5)
ax.set_ylabel("% de participantes (huelgas ordinarias)")
fig.subplots_adjust(right=0.83)
guardar(fig, "g13_educacion_sanidad_conflictos_2000_2026",
        f"La educación pasa de aportar un {es(med(2000, 2009, 'pct_part_educacion'))} % de los huelguistas en 2000–2009 a un {es(med(2016, 2025, 'pct_part_educacion'))} % en 2016–2025",
        FUENTE_C + " Educación: rama CNAE-93 (2000–2008) y división 85 (desde 2009). Sanidad: rama sanitaria, veterinaria y social (2000–2008) y divisiones 86–88 (desde 2009).",
        "Desde 2017 no se recogen las huelgas de sector de ámbito estatal, por lo que las grandes huelgas sanitarias y educativas estatales quedan fuera.")

# ------------------------------------------------------------------ 14. convocantes (múltiplos)
cv = d["conv"]
orgs = [("comites", "Comités y delegados"), ("CCOO", "CCOO"), ("UGT", "UGT"), ("CGT", "CGT"),
        ("ELA", "ELA"), ("CIG", "CIG"), ("USO", "USO"), ("otros_sindicatos", "Otros sindicatos")]
fig, axs = plt.subplots(2, 4, figsize=(12, 5.4), sharex=True, sharey=True)
fig.subplots_adjust(left=0.07, right=0.98, top=0.86, bottom=0.08, hspace=0.35, wspace=0.12)
for axi, (o, nom) in zip(axs.flat, orgs):
    q = cv[cv.convocante == o].set_index("anio")
    if o == "CIG":  # 2000-2013: INTG (CIG aparece desde 2014)
        q2 = cv[cv.convocante == "INTG"].set_index("anio")
        axi.plot(q2.index, q2.pct_huelgas, color=GRIS, lw=1.2, ls=":")
        axi.plot(q2.index, q2.pct_participantes, color=ROJO, lw=1.2, ls=":")
    axi.plot(q.index, q.pct_huelgas, color=GRIS, lw=2)
    axi.plot(q.index, q.pct_participantes, color=ROJO, lw=2)
    axi.set_title(nom, fontsize=13, fontweight="bold", color=NEGRO, loc="left")
    axi.yaxis.set_major_formatter(mt.FuncFormatter(pct))
    axi.set_ylim(0, 100)
    axi.set_xticks([2000, 2012, 2025])
    axi.tick_params(labelsize=10.5)
    if o in ("CGT",):
        axi.axvspan(1999.5, 2013.5, color="#f3f3f3", lw=0)
        axi.text(2006.5, 85, "en «otros»\nhasta 2013", ha="center", fontsize=9.5, color=TINTA2)
    if o == "CIG":
        axi.text(2006.5, 85, "hasta 2013:\nINTG (punteado)", ha="center", fontsize=9.5, color=TINTA2)
fig.legend(handles=[plt.Line2D([], [], color=GRIS, lw=2), plt.Line2D([], [], color=ROJO, lw=2)],
           labels=["% de las huelgas", "% de los participantes"], loc="upper right", ncol=2, fontsize=12)
guardar(fig, "g14_convocantes_2000_2025",
        "CCOO y UGT convocan pocas huelgas pero están en las más numerosas; con los comités pasa lo contrario",
        FUENTE_C + " Una huelga puede tener hasta cuatro convocantes: los porcentajes no suman 100.",
        "CGT y CIG no se publican por separado hasta 2014. No hay datos de convocantes en los mensuales de 2026.")

# ------------------------------------------------------------------ 15. comités: huelgas vs participantes
cm = cv[cv.convocante == "comites"].set_index("anio")
sind = cv[cv.convocante.isin(["CCOO", "UGT"])].groupby("anio")[["pct_huelgas", "pct_participantes"]].mean()
fig, ax = nuevo()
linea(ax, cm.index, cm.pct_huelgas.values, NEGRO, f"Comités: % de huelgas ({es(cm.loc[2025, 'pct_huelgas'])} %)", ms=5)
linea(ax, cm.index, cm.pct_participantes.values, ROJO, f"Comités: % de participantes ({es(cm.loc[2025, 'pct_participantes'])} %)", ms=5)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 70)
ax.set_xlim(1999.5, 2031.5)
fig.subplots_adjust(right=0.74)
ax.set_ylabel("%")
guardar(fig, "g15_comites_2000_2025",
        f"Los comités convocan cada vez menos huelgas: del {es(cm.loc[2000:2009, 'pct_huelgas'].mean())} % en 2000–2009 al {es(cm.loc[2016:2025, 'pct_huelgas'].mean())} % en 2016–2025",
        FUENTE_C + " Delegados o comités de empresa como convocantes.")

# ------------------------------------------------------------------ 16. motivos
fig, ax = nuevo()
linea(ax, kc.index, kc.pct_huelgas_negc.values, ROJO, "Negociación colectiva", ms=5)
linea(ax, kc.index, kc.pct_huelgas_nolab.values, NEGRO, "Motivos no\nestrictamente laborales", ms=5)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 60)
ax.set_xlim(1999.5, 2030)
ax.set_ylabel("% de las huelgas")
fig.subplots_adjust(right=0.80)
guardar(fig, "g16_motivos_2000_2026",
        "La negociación colectiva motiva entre el 43 % y el 54 % de las huelgas desde 2022, frente a un tercio en la década de 2000",
        FUENTE_C + " 2026: enero–agosto.",
        "Motivos no estrictamente laborales: causa sindical, solidaridad, política económica y social y otras.")

# ------------------------------------------------------------------ 17. público
fig, ax = nuevo()
linea(ax, kc.index, kc.pct_part_publico.values, ROJO, "% de participantes", ms=5)
linea(ax, kc.index, kc.pct_huelgas_publico.values, NEGRO, "% de huelgas", ms=5)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 80)
ax.set_xlim(1999.5, 2029)
ax.set_ylabel("Sector público, %")
fig.subplots_adjust(right=0.82)
guardar(fig, "g17_publico_2000_2026",
        "Solo una de cada seis huelgas es del sector público, pero en 2023–2025 reunió a más de la mitad de los huelguistas",
        FUENTE_C + " Sector público: Administraciones y empresas públicas. Denominador: privado + público + mixto. 2026: enero–agosto.")

# ------------------------------------------------------------------ 18. empresa vs sector
fig, ax = nuevo()
linea(ax, kc.index, kc.pct_huelgas_empresa.values, NEGRO, "Huelgas de empresa:\n% de las huelgas", ms=5)
linea(ax, kc.index, kc.pct_part_sector.values, ROJO, "Huelgas de sector:\n% de participantes", ms=5)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 105)
ax.set_xlim(1999.5, 2030)
fig.subplots_adjust(right=0.80)
guardar(fig, "g18_empresa_sector_2000_2026",
        "Nueve de cada diez huelgas son de empresa, pero las de sector deciden cuánta gente para",
        FUENTE_C + " Huelgas ordinarias (sin generales). 2026: enero–agosto.")

# ------------------------------------------------------------------ 19. duración
fig, ax = nuevo()
kd = kc.loc[2000:2025]
linea(ax, kd.index, kd.pct_d1.values, NEGRO, "1 día", ms=5)
linea(ax, kd.index, (kd.pct_d6_10 + kd.pct_d11_20 + kd.pct_d21_30 + kd.pct_d30).values, ROJO, "Más de 5 días", ms=5)
linea(ax, kd.index, kd.pct_dnt.values, GRIS, "No terminadas\nal cierre del año", ms=0, lw=1.6)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 60)
ax.set_xlim(1999.5, 2028.5)
ax.set_ylabel("% de las huelgas")
fig.subplots_adjust(right=0.82)
guardar(fig, "g19_duracion_2000_2025",
        "Crecen las huelgas que siguen abiertas al acabar el año: del 3 % en 2000–2005 al 17 % en 2024–2025",
        FUENTE_C + " Días laborables de duración. No hay datos de duración en los mensuales de 2026.")

# ------------------------------------------------------------------ 20. acuerdo
fig, ax = nuevo()
linea(ax, kd.index, kd.pct_huelgas_acuerdo.values, ROJO, f"{es(kd.loc[2025, 'pct_huelgas_acuerdo'])} % en 2025", ms=6)
ax.axvline(2013.5, color=GRIS, lw=1, ls=":")
ax.text(2013.7, 52, "Cambio de cuestionario\ny de categorías (2014)", fontsize=11, color=TINTA2)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylim(0, 60)
ax.set_xlim(1999.5, 2028)
ax.set_ylabel("% de huelgas terminadas con acuerdo")
guardar(fig, "g20_acuerdo_2000_2025",
        "Cada vez menos huelgas terminan con acuerdo: del 40 % en la década de 2000 al 21 % en 2019–2025",
        FUENTE_C + " % sobre huelgas terminadas en el año.",
        "Hasta 2013 «con acuerdo» incluye «sin predominio de ninguna de las partes»; la serie tiene un salto en 2014.")

# ------------------------------------------------------------------ 21. CCAA tasa 2026
t = d["tasas"]
cc = t[(t.grupo.str.startswith("COMUNIDADES")) & (t.categoria.str.isupper())].copy()
cc = cc[~cc.categoria.str.contains("TOTAL")]
nomb = {"PAÍS VASCO": "País Vasco", "NAVARRA (COMUNIDAD FORAL DE)": "Navarra", "CATALUÑA": "Cataluña",
        "MADRID (COMUNIDAD DE)": "Madrid", "COMUNITAT VALENCIANA": "C. Valenciana", "GALICIA": "Galicia",
        "ANDALUCÍA": "Andalucía", "ARAGÓN": "Aragón", "ASTURIAS (PRINCIPADO DE)": "Asturias",
        "BALEARS (ILLES)": "Baleares", "CANARIAS": "Canarias", "CANTABRIA": "Cantabria",
        "CASTILLA-LA MANCHA": "Castilla-La Mancha", "CASTILLA Y LEÓN": "Castilla y León", "EXTREMADURA": "Extremadura",
        "MURCIA (REGIÓN DE)": "Murcia", "RIOJA (LA)": "La Rioja", "CEUTA": "Ceuta", "MELILLA": "Melilla"}
cc["nom"] = cc.categoria.map(lambda s: nomb.get(s.strip(), s.title()))
cc = cc.sort_values("jornadas_por_1000_afiliados")
fig, ax = nuevo()
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
colc = [ROJO if n == "C. Valenciana" else (NEGRO if n == "País Vasco" else GRIS) for n in cc.nom]
ax.barh(cc.nom, cc.jornadas_por_1000_afiliados, color=colc, height=0.7)
for n, v_ in zip(cc.nom, cc.jornadas_por_1000_afiliados):
    ax.text(v_ + 3, n, es(v_, 1), va="center", fontsize=10.5, color=NEGRO)
tm = t[t.categoria == "TOTAL"].jornadas_por_1000_afiliados.iloc[0]
ax.axvline(tm, color=NEGRO, ls="--", lw=1.2)
ax.text(tm + 3, 0.2, f"España: {es(tm, 1)}", fontsize=11)
ax.tick_params(axis="y", labelsize=11)
ax.set_xlabel("Jornadas no trabajadas por cada 1.000 afiliados, enero–octubre de 2026")
fig.subplots_adjust(left=0.17)
guardar(fig, "g21_ccaa_tasa_2026",
        "En 2026 el País Vasco casi triplica la intensidad huelguística media; Galicia y la Comunitat Valenciana le siguen",
        FUENTE_S + " HUE-SS-5, acumulado enero–octubre de 2026, incluye huelgas generales (17-M en País Vasco y Navarra).")

# ------------------------------------------------------------------ 22. CCAA peso en huelgas (conflictos)
tr = d["terr"]
cca = tr[tr.nivel == "ccaa"].pivot(index="anio", columns="territorio", values="huelgas")
sh = cca.div(cca.sum(axis=1), axis=0) * 100
a = sh.loc[2000:2009].mean(); b = sh.loc[2016:2025].mean()
orden = b.sort_values().index
fig, ax = nuevo()
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
yi = np.arange(len(orden))
ax.barh(yi + 0.19, b[orden], height=0.36, color=ROJO, label="2016–2025")
ax.barh(yi - 0.19, a[orden], height=0.36, color=GRIS, label="2000–2009")
ax.set_yticks(yi, orden)
ax.tick_params(axis="y", labelsize=11)
for i, o in enumerate(orden):
    ax.text(b[o] + 0.4, i + 0.19, es(b[o], 1), va="center", fontsize=10)
ax.xaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_xlabel("% de las huelgas con repercusión en cada comunidad (media anual)")
ax.legend(loc="lower right")
fig.subplots_adjust(left=0.17)
guardar(fig, "g22_ccaa_peso_huelgas",
        "El País Vasco concentra más de una de cada cuatro huelgas; Cataluña y Madrid le siguen a distancia",
        FUENTE_C + " Reparto por repercusión territorial: una huelga que afecta a varias comunidades cuenta en cada una.")

# ------------------------------------------------------------------ 23. Castellón conflictos
cs = tr[tr.territorio == "Castellón"].set_index("anio")
fig, ax = nuevo()
xs2 = cs.index.values
ax.bar(xs2, cs.huelgas, color=[NEGRO] * (len(xs2) - 1) + [GRIS], width=0.7, edgecolor="white")
for y_ in xs2:
    ax.text(y_, cs.loc[y_, "huelgas"] + 0.4, es(cs.loc[y_, "huelgas"]), ha="center", fontsize=10.5, color=TINTA2)
ax.set_ylabel("Huelgas con repercusión en Castellón")
ax.text(2026, -2.2, "ene–ago", ha="center", fontsize=10, color=TINTA2)
guardar(fig, "g23_castellon_huelgas_2000_2026",
        "Castellón pasa de 18 huelgas al año de media en 2000–2009 a 9 en 2014–2025",
        FUENTE_C + " Repercusión territorial en la provincia. 2026: enero–agosto, provisional.")

# ------------------------------------------------------------------ 24. Castellón participantes y jornadas (conflictos)
fig, ax = nuevo()
ax.bar(xs2, cs.jornadas / 1e3, color=[NEGRO] * (len(xs2) - 1) + [GRIS], width=0.7, edgecolor="white")
ax.set_yscale("log")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: es(v, 1) if v < 1 else es(v)))
for y_ in xs2:
    ax.text(y_, cs.loc[y_, "jornadas"] / 1e3 * 1.12, es(cs.loc[y_, "jornadas"] / 1e3, 1), ha="center", fontsize=9.5,
            color=ROJO if y_ == 2002 else TINTA2, rotation=90 if cs.loc[y_, "jornadas"] >= 10000 else 0, va="bottom")
ax.set_ylabel("Miles de jornadas no trabajadas (escala logarítmica)")
ax.set_ylim(0.05, 200)
guardar(fig, "g24_castellon_jornadas_2000_2026",
        "Castellón perdía más de 9.000 jornadas al año en 2000–2002; desde 2014 se mueve entre 85 y 3.551",
        FUENTE_C + " 2002 incluye la huelga general del 20-J. 2026: enero–agosto, provisional.",
        "Escala logarítmica: cada línea multiplica por diez.")

# ------------------------------------------------------------------ 25. Castellón SS
st = d["ss_terr"]
cs2 = st[st.territorio == "Castellón"].set_index("anio")
fig, ax = nuevo()
ax.bar(cs2.index, cs2.jornadas / 1e3, color=[NEGRO] * (len(cs2) - 1) + [ROJO], width=0.6, edgecolor="white")
for y_ in cs2.index:
    ax.text(y_, cs2.loc[y_, "jornadas"] / 1e3 + 0.6, f"{es(cs2.loc[y_, 'jornadas'])} jornadas\n{es(cs2.loc[y_, 'participantes'])} participantes",
            ha="center", fontsize=11, color=NEGRO)
ax.set_ylim(0, 50)
ax.set_xticks(cs2.index, [str(i) if i < 2026 else "2026\nene–oct" for i in cs2.index])
ax.set_ylabel("Miles de jornadas no trabajadas")
guardar(fig, "g25_castellon_ss_2022_2026",
        "En 2026 Castellón multiplica por seis las jornadas de huelga de 2024, su anterior máximo desde 2022",
        FUENTE_S + " Provincia de cotización, incluye huelgas generales. 2026: enero–octubre, provisional.")

# ------------------------------------------------------------------ 26. provincias tasa
pv = t[(t.grupo.str.startswith("COMUNIDADES")) & (~t.categoria.str.isupper())].copy()
pv = pv.sort_values("jornadas_por_1000_afiliados", ascending=False).head(15).iloc[::-1]
fig, ax = nuevo()
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
colp = [ROJO if c.startswith("Castell") else GRIS for c in pv.categoria]
ax.barh(pv.categoria, pv.jornadas_por_1000_afiliados, color=colp, height=0.7)
for c_, v_ in zip(pv.categoria, pv.jornadas_por_1000_afiliados):
    ax.text(v_ + 3, c_, es(v_, 1), va="center", fontsize=11, color=NEGRO)
ax.axvline(tm, color=NEGRO, ls="--", lw=1.2)
ax.text(tm + 3, 14.6, f"España: {es(tm, 1)}", fontsize=11)
ax.set_xlabel("Jornadas no trabajadas por cada 1.000 afiliados, enero–octubre de 2026")
fig.subplots_adjust(left=0.17)
guardar(fig, "g26_provincias_tasa_2026",
        "Castellón es la tercera provincia con más intensidad huelguística en 2026, tras Álava y Gipuzkoa",
        FUENTE_S + " HUE-SS-5, provincia de cotización, acumulado enero–octubre de 2026, incluye huelgas generales.")

# gráficos de evolución del perfil (edad, actividad): g27-g31
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "graficos_perfil.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "graficos_sexo.py")).read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "graficos_periodos.py")).read())

with open(os.path.join(BASE, "informe", "graficos.json"), "w") as fh:
    json.dump(INDICE, fh, ensure_ascii=False, indent=1)
print(len(INDICE), "gráficos")
