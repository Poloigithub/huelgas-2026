# Se ejecuta dentro de graficos.py tras graficos_perfil.py.
# Perfil tipo de quien hace huelga (2026) y diferencias entre hombres y mujeres jóvenes (2018-2026).
import pandas as pd
from tabla import Hoja, norm as _norm, num as _num, esnum as _esnum

CR = pd.read_csv(os.path.join(SER, "20_ss_cruces_sexo_2018_2026.csv"))
CR["cat"] = CR.categoria.map(_norm)
JOV = ["de 16 a 19 anos", "de 20 a 24 anos", "de 25 a 29 anos"]
MED = ["de 30 a 34 anos", "de 35 a 39 anos", "de 40 a 44 anos", "de 45 a 49 anos"]


def r1(y, var):
    return CR[(CR.anio == y) & (CR.variable == var) & (CR.hoja == "HUE-SS-R1")].set_index("cat")[["total", "hombres", "mujeres"]]


def r2(y, var):
    return CR[(CR.anio == y) & (CR.variable == var) & (CR.hoja == "HUE-SS-R2")].set_index("cat")[["total", "hombres", "mujeres"]]


# ---------------- jóvenes por sexo
jv = []
for y in range(2018, 2027):
    p_, j_ = r1(y, "participantes"), r1(y, "jornadas")
    pj, jj = p_.loc[JOV].sum(), j_.loc[JOV].sum()
    p24, p2529 = p_.loc[JOV[:2]].sum(), p_.loc[JOV[2]]
    pa, ja = p_.loc["total"] - pj, j_.loc["total"] - jj
    jv.append({"anio": y, "jov_total": pj.total, "jov_hombres": pj.hombres, "jov_mujeres": pj.mujeres,
               "pct_mujeres_jovenes": pj.mujeres / pj.total * 100, "pct_mujeres_30mas": pa.mujeres / pa.total * 100,
               "pct_mujeres_16_24": p24.mujeres / p24.total * 100, "pct_mujeres_25_29": p2529.mujeres / p2529.total * 100,
               "pct_jovenes_entre_hombres": pj.hombres / p_.loc["total"].hombres * 100,
               "pct_jovenes_entre_mujeres": pj.mujeres / p_.loc["total"].mujeres * 100,
               "jorn_por_part_jov_hombres": jj.hombres / pj.hombres, "jorn_por_part_jov_mujeres": jj.mujeres / pj.mujeres,
               "jorn_por_part_30mas_hombres": ja.hombres / pa.hombres, "jorn_por_part_30mas_mujeres": ja.mujeres / pa.mujeres})
JV = pd.DataFrame(jv).set_index("anio")
JV.to_csv(os.path.join(SER, "21_ss_jovenes_por_sexo_2018_2026.csv"), float_format="%.3f")

# ---------------- perfil tipo 2026 y propensión
t6 = Hoja(S26 if "S26" in globals() else "hue_SS_10_26.xls", "HUE-SS-6")
sec_tasas = {}
for r in t6.filas:
    txt = [str(c).strip() for c in r if c not in (None, "") and not _esnum(c)]
    v = [_num(c) for c in r if _esnum(c)]
    if txt and len(v) >= 6:
        sec_tasas[txt[0]] = (v[3], v[4], v[5])   # acumulado: participantes, jornadas, tasa
af_tot = tas.loc["TOTAL", "afiliados_implicitos"]
def af_sec(k):
    p_, j_, t_ = sec_tasas[k]
    return j_ / t_ * 1000 / af_tot * 100
SEC_Q = [k for k in sec_tasas if k.startswith("Q -")][0]
SEC_R = [k for k in sec_tasas if k.startswith("R -")][0]
p26 = r1(2026, "participantes"); q26 = r2(2026, "participantes")
tot26 = p26.loc["total", "total"]
af = lambda c: tas.loc[c, "pct_entre_afiliados"]
rasgos = [
    ("Es mujer", p26.loc["total", "mujeres"] / tot26 * 100, af("Mujeres")),
    ("Tiene de 30 a 49 años", p26.loc[MED].total.sum() / tot26 * 100,
     sum(af(c) for c in ("DE 30 A 34 AÑOS", "DE 35 A 39 AÑOS", "DE 40 A 44 AÑOS", "DE 45 A 49 AÑOS"))),
    ("Es mujer y tiene de 30 a 49 años", p26.loc[MED].mujeres.sum() / tot26 * 100, None),
    ("Tiene nacionalidad española", p26.loc["espanoles", "total"] / tot26 * 100, af("Españoles")),
    ("Contrato indefinido a jornada completa", q26.loc["indefinido tiempo completo", "total"] / tot26 * 100, af("Indefinido Tiempo Completo")),
    ("Trabaja en educación", sec_tasas[SEC_Q][0] / tot26 * 100, af_sec(SEC_Q)),
    ("Trabaja en educación, sanidad o serv. sociales", (sec_tasas[SEC_Q][0] + sec_tasas[SEC_R][0]) / tot26 * 100,
     af_sec(SEC_Q) + af_sec(SEC_R)),
    ("Para en una huelga de sector", q26.loc["sector"].total / tot26 * 100, None),
    ("Para la jornada completa (huelga total)", q26.loc["huelga total", "total"] / tot26 * 100, None),
]
PT = pd.DataFrame(rasgos, columns=["rasgo", "pct_huelguistas", "pct_afiliados"])
PT["indice_representacion"] = PT.pct_huelguistas / PT.pct_afiliados
PT.to_csv(os.path.join(SER, "22_perfil_tipo_2026.csv"), float_format="%.2f", index=False)

# ---- g32 perfil tipo
fig, ax = nuevo()
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
yi = np.arange(len(PT))[::-1]
ax.barh(yi + 0.19, PT.pct_huelguistas, height=0.36, color=ROJO, label="Huelguistas 2026")
ax.barh(yi - 0.19, PT.pct_afiliados.fillna(0), height=0.36, color=GRIS, label="Afiliados 2026")
for i, r in PT.iterrows():
    ax.text(r.pct_huelguistas + 0.8, yi[i] + 0.19, f"{es(r.pct_huelguistas, 1)} %", va="center", fontsize=11, color=NEGRO, fontweight="bold")
    if r.pct_afiliados == r.pct_afiliados:
        ax.text(r.pct_afiliados + 0.8, yi[i] - 0.19, f"{es(r.pct_afiliados, 1)} %", va="center", fontsize=10.5, color=TINTA2)
    else:
        ax.text(0.8, yi[i] - 0.19, "sin dato para afiliados", va="center", fontsize=10, color=TINTA2, style="italic")
ax.set_yticks(yi, PT.rasgo)
ax.set_xlim(0, 108)
ax.xaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
fig.subplots_adjust(left=0.33, top=0.90)
guardar(fig, "g32_perfil_tipo_2026",
        "Perfil tipo en 2026: mujer, de 30 a 49 años, española, indefinida a jornada completa y de la educación o la sanidad",
        FUENTE_S + " Enero–octubre de 2026, con huelgas generales (HUE-SS-R1, R2 y SS-6). Afiliados: deducido de las tasas por 1.000 afiliados (HUE-SS-5 y SS-6).",
        "Cada barra es un rasgo por separado. La estadística no publica el cruce de todos a la vez; el único cruce disponible es por sexo.")

# ---- g33 propensión
grp = [("Actividad", [("Educación", sec_tasas[SEC_Q][2]), ("Sanidad y serv. sociales", sec_tasas[SEC_R][2]),
                      ("Industria manufacturera", sec_tasas[[k for k in sec_tasas if k.startswith("C -")][0]][2]),
                      ("Finanzas y seguros", sec_tasas[[k for k in sec_tasas if k.startswith("L -")][0]][2]),
                      ("Transporte", sec_tasas[[k for k in sec_tasas if k.startswith("H -")][0]][2]),
                      ("Administración pública", sec_tasas[[k for k in sec_tasas if k.startswith("P -")][0]][2]),
                      ("Comercio", sec_tasas[[k for k in sec_tasas if k.startswith("G -")][0]][2]),
                      ("Hostelería", sec_tasas[[k for k in sec_tasas if k.startswith("I -")][0]][2])]),
       ("Contrato", [("Temporal, jornada completa", tas.loc["Temporal Tiempo Completo", "jornadas_por_1000_afiliados"]),
                     ("Indefinido, jornada completa", tas.loc["Indefinido Tiempo Completo", "jornadas_por_1000_afiliados"]),
                     ("Indefinido, parcial", tas.loc["Indefinido Tiempo Parcial", "jornadas_por_1000_afiliados"])]),
       ("Edad", [("30–34 años", tas.loc["DE 30 A 34 AÑOS", "jornadas_por_1000_afiliados"]),
                 ("50–54 años", tas.loc["DE 50 A 54 AÑOS", "jornadas_por_1000_afiliados"]),
                 ("20–24 años", tas.loc["DE 20 A 24 AÑOS", "jornadas_por_1000_afiliados"])]),
       ("Sexo y nacionalidad", [("Mujeres", tas.loc["Mujeres", "jornadas_por_1000_afiliados"]),
                                ("Hombres", tas.loc["Hombres", "jornadas_por_1000_afiliados"]),
                                ("Españoles", tas.loc["Españoles", "jornadas_por_1000_afiliados"]),
                                ("Extranjeros", tas.loc["Extranjeros", "jornadas_por_1000_afiliados"])])]
etqs, vals, ypos, cab = [], [], [], []
y0 = 0
for g_, items in grp:
    cab.append((g_, y0)); y0 += 1
    for e_, v_ in items:
        etqs.append(e_); vals.append(v_); ypos.append(y0); y0 += 1
    y0 += 0.4
fig, ax = plt.subplots(figsize=(12, 5.4))
fig.subplots_adjust(left=0.22, right=0.97, top=0.97, bottom=0.10)
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
med_ = tas.loc["TOTAL", "jornadas_por_1000_afiliados"]
ax.barh(ypos, vals, height=0.72, color=[ROJO if v_ > med_ else GRIS for v_ in vals])
for yp, v_ in zip(ypos, vals):
    ax.text(v_ + 4, yp, es(v_, 1), va="center", fontsize=10.5)
for g_, yp in cab:
    ax.text(-4, yp, g_.upper(), ha="right", va="center", fontsize=10.5, fontweight="bold", color=NEGRO)
ax.set_yticks(ypos, etqs)
ax.tick_params(axis="y", labelsize=10.5, length=0)
ax.invert_yaxis()
ax.axvline(med_, color=NEGRO, ls="--", lw=1.2)
ax.text(med_ + 4, -0.2, f"Media: {es(med_, 1)}", fontsize=10.5)
ax.set_xlabel("Jornadas no trabajadas por cada 1.000 afiliados de cada grupo, enero–octubre de 2026")
guardar(fig, "g33_propension_2026",
        "La probabilidad de hacer huelga la marca sobre todo el sector: en educación es cinco veces la media",
        FUENTE_S + " HUE-SS-5 (personas) y HUE-SS-6 (secciones CNAE 2025). Acumulado enero–octubre de 2026, con huelgas generales.",
        "En bermellón, los grupos por encima de la media.")

# ---- g34 jóvenes por sexo (tres paneles)
fig, axs = plt.subplots(1, 3, figsize=(12, 5.4))
fig.subplots_adjust(left=0.05, right=0.93, top=0.84, bottom=0.10, wspace=0.55)
xs3 = JV.index.values
pan = [("% de mujeres", [("pct_mujeres_jovenes", ROJO, "16–29"), ("pct_mujeres_30mas", NEGRO, "30 y más")], (40, 80)),
       ("% de jóvenes (16–29)", [("pct_jovenes_entre_mujeres", ROJO, "Mujeres"), ("pct_jovenes_entre_hombres", NEGRO, "Hombres")], (0, 18)),
       ("Jornadas por participante,\njóvenes (16–29)", [("jorn_por_part_jov_hombres", NEGRO, "Hombres"), ("jorn_por_part_jov_mujeres", ROJO, "Mujeres")], (0, 3.5))]
for axi, (tit_, series_, lim) in zip(axs, pan):
    for c_, col_, lab_ in series_:
        axi.plot(xs3, JV[c_], color=col_, lw=2.2, marker="o", ms=4.5, markeredgecolor="white")
        axi.annotate(lab_, (xs3[-1], JV[c_].iloc[-1]), xytext=(6, 0), textcoords="offset points", va="center",
                     fontsize=11, color=col_, fontweight="bold")
    axi.set_title(tit_, fontsize=12.5, fontweight="bold", loc="left", color=NEGRO)
    axi.set_ylim(*lim)
    axi.set_xticks([2018, 2022, 2026])
    axi.tick_params(labelsize=10.5)
    if lim[1] > 10:
        axi.yaxis.set_major_formatter(mt.FuncFormatter(pct))
guardar(fig, "g34_jovenes_por_sexo_2018_2026",
        "Entre los huelguistas jóvenes hay aún más mujeres que entre los mayores, pero los hombres jóvenes paran más días",
        FUENTE_S + " HUE-SS-R1 de diciembre (2019–2025) y octubre de 2026; 2018 deducido. Con huelgas generales.",
        "Jornadas por participante: jornadas no trabajadas ÷ participantes. No se publican afiliados por sexo y edad a la vez, así que no se puede calcular la tasa de huelga de cada grupo.")
