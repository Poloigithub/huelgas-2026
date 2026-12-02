# Se ejecuta dentro de graficos.py (comparte estilos, d, kp, tas, guardar, es, ...).
# Evolución del perfil de quien hace huelga: edad, sexo, contrato y actividad (proxy de la profesión).
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

SER = os.path.join(BASE, "series")
P18 = pd.read_csv(os.path.join(SER, "17_ss_perfil_2018_deducido.csv")).set_index("categoria")
P18 = P18[~P18.index.duplicated()]   # TOTAL aparece en R1 y R2
GA = pd.read_csv(os.path.join(SER, "18_grupos_actividad.csv"))
EDS = ["16_a_19", "20_a_24", "25_a_29", "30_a_34", "35_a_39", "40_a_44", "45_a_49", "50_a_54", "55_a_59", "60_a_64", "65_y_mas"]
MID = [17.5, 22, 27, 32, 37, 42, 47, 52, 57, 62, 67]
ETQ18 = ["DE 16 A 19 AÑOS", "DE 20 A 24 AÑOS", "DE 25 A 29 AÑOS", "DE 30 A 34 AÑOS", "DE 35 A 39 AÑOS", "DE 40 A 44 AÑOS",
         "DE 45 A 49 AÑOS", "DE 50 A 54 AÑOS", "DE 55 A 59 AÑOS", "DE 60 A 64 AÑOS", "DE 65 Y MÁS AÑOS"]

# ---- perfil 2018-2026 (2018 deducido de las variaciones publicadas en diciembre de 2019)
pf = pd.DataFrame(index=range(2018, 2027), dtype=float)
t18 = P18.loc["TOTAL", "part_2018_total"]
reparto = {}
for y in range(2018, 2027):
    if y == 2018:
        sh = [P18.loc[e, "part_2018_total"] / t18 * 100 for e in ETQ18]
        pf.loc[y, "mujeres"] = P18.loc["TOTAL", "part_2018_mujeres"] / t18 * 100
        pf.loc[y, "extranjeros"] = P18.loc["Extranjeros", "part_2018_total"] / t18 * 100
        pf.loc[y, "indef_completa"] = P18.loc["Indefinido Tiempo Completo", "part_2018_total"] / t18 * 100
        pf.loc[y, "temp_completa"] = P18.loc["Temporal Tiempo Completo", "part_2018_total"] / t18 * 100
    else:
        sh = [kp.loc[y, "pct_edad_" + e] for e in EDS]
        pf.loc[y, "mujeres"] = kp.loc[y, "pct_mujeres"]
        pf.loc[y, "extranjeros"] = kp.loc[y, "pct_extranjeros"]
        pf.loc[y, "indef_completa"] = kp.loc[y, "pct_indef_completa"]
        pf.loc[y, "temp_completa"] = kp.loc[y, "pct_temp_completa"]
    reparto[y] = sh
    pf.loc[y, "edad_media"] = sum(s * m for s, m in zip(sh, MID)) / sum(sh)
    pf.loc[y, "menos30"] = sum(sh[:3]); pf.loc[y, "30_39"] = sum(sh[3:5]); pf.loc[y, "40_49"] = sum(sh[5:7]); pf.loc[y, "50mas"] = sum(sh[7:])
ga_ss = GA[GA.fuente == "Seguridad Social"].pivot(index="grupo", columns="anio", values="pct")
for y in range(2019, 2027):
    pf.loc[y, "educ_sanidad"] = ga_ss.loc[["Educación", "Sanidad", "Residencias y servicios sociales"], y].sum()
af_ed = list(tas[tas.grupo == "EDAD"].pct_entre_afiliados.values)
af_media = sum(s * m for s, m in zip(af_ed, MID)) / sum(af_ed)
pf.to_csv(os.path.join(SER, "19_ss_perfil_evolucion_2018_2026.csv"), float_format="%.2f", index_label="anio")

# ---- g27 estructura de edad
fig, ax = nuevo()
ax.grid(axis="y", visible=False)
cols4 = ["#f7c3b3", "#ef8263", ROJO, "#8c230d"]
bandas = [("menos30", "Menos de 30"), ("30_39", "30–39"), ("40_49", "40–49"), ("50mas", "50 y más")]
xs_ = list(range(2018, 2027)) + [2028]
vals = {b: [pf.loc[y, b] for y in range(2018, 2027)] + [None] for b, _ in bandas}
afb = {"menos30": sum(af_ed[:3]), "30_39": sum(af_ed[3:5]), "40_49": sum(af_ed[5:7]), "50mas": sum(af_ed[7:])}
for b, _ in bandas:
    vals[b][-1] = afb[b]
fondo = np.zeros(len(xs_))
for (b, nom), c in zip(bandas, cols4):
    v = np.array(vals[b])
    ax.bar(xs_, v, bottom=fondo, color=c, width=0.72, edgecolor="white", linewidth=2, label=nom)
    for x_, vv, f0 in zip(xs_, v, fondo):
        ax.text(x_, f0 + vv / 2, f"{vv:.0f}", ha="center", va="center", fontsize=11,
                color="white" if c in (ROJO, "#8c230d") else NEGRO)
    fondo += v
ax.set_xticks(xs_, [("2018*" if y == 2018 else ("2026\nene–oct" if y == 2026 else str(y))) for y in xs_[:-1]] + ["Afiliados\n2026"])
ax.set_ylim(0, 100)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylabel("% de participantes")
ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), title="Edad", title_fontsize=12, fontsize=12)
fig.subplots_adjust(right=0.83)
guardar(fig, "g27_edad_estructura_2018_2026",
        "Cada año, entre el 56 % y el 64 % de los huelguistas tiene de 30 a 49 años; los menores de 30 nunca pasan del 13 %",
        FUENTE_S + " Incluye huelgas generales. *2018 deducido de las variaciones interanuales publicadas en diciembre de 2019.",
        "Afiliados 2026: reparto deducido de la tasa por 1.000 afiliados (HUE-SS-5).")

# ---- g28 edad media
fig, ax = nuevo()
yy_ = pf.index.values
linea(ax, yy_, pf.edad_media.values, ROJO, f"Huelguistas: {es(pf.loc[2026, 'edad_media'], 1)} años", ms=7)
ax.axhline(af_media, color=NEGRO, ls="--", lw=1.4)
ax.text(2018, af_media - 0.35, f"Edad media de las personas afiliadas (2026): {es(af_media, 1)} años", fontsize=12)
for y_ in (2018, 2021, 2024):
    ax.annotate(es(pf.loc[y_, "edad_media"], 1), (y_, pf.loc[y_, "edad_media"]), xytext=(0, 10), textcoords="offset points",
                ha="center", fontsize=11.5, color=ROJO)
ax.set_ylim(38, 48)
ax.set_xlim(2017.6, 2028)
ax.set_ylabel("Edad media estimada (años)")
guardar(fig, "g28_edad_media_2018_2026",
        f"La edad media de quien hace huelga oscila entre {es(pf.edad_media.min(), 1)} y {es(pf.edad_media.max(), 1)} años, muy cerca de la de las personas afiliadas ({es(af_media, 1)})",
        FUENTE_S + " Edad media estimada con el punto medio de cada tramo de cinco años (65 y más = 67). 2018 deducido.")

# ---- g29 múltiplos del perfil
paneles = [("mujeres", "% mujeres", tas.loc["Mujeres", "pct_entre_afiliados"]),
           ("edad_media", "Edad media (años)", af_media),
           ("menos30", "% menores de 30", afb["menos30"]),
           ("extranjeros", "% extranjeros", tas.loc["Extranjeros", "pct_entre_afiliados"]),
           ("indef_completa", "% indefinido a jornada completa", tas.loc["Indefinido Tiempo Completo", "pct_entre_afiliados"]),
           ("educ_sanidad", "% educación, sanidad y serv. sociales", None)]
fig, axs = plt.subplots(2, 3, figsize=(12, 5.4), sharex=True)
fig.subplots_adjust(left=0.05, right=0.98, top=0.88, bottom=0.08, hspace=0.42, wspace=0.22)
for axi, (c, nom, ref) in zip(axs.flat, paneles):
    v = pf[c]
    axi.plot(v.index, v.values, color=ROJO, lw=2.2, marker="o", ms=5, markeredgecolor="white")
    if ref is not None:
        axi.axhline(ref, color=NEGRO, ls="--", lw=1.1)
    axi.set_title(nom, fontsize=12.5, fontweight="bold", loc="left", color=NEGRO)
    lo, hi = np.nanmin(list(v.values) + ([ref] if ref else [])), np.nanmax(list(v.values) + ([ref] if ref else []))
    pad = (hi - lo) * 0.35 + 1
    axi.set_ylim(max(0, lo - pad), hi + pad)
    last = v.dropna()
    axi.annotate(es(last.iloc[-1], 1), (last.index[-1], last.iloc[-1]), xytext=(0, 8), textcoords="offset points",
                 ha="center", fontsize=11, color=ROJO, fontweight="bold")
    axi.annotate(es(last.iloc[0], 1), (last.index[0], last.iloc[0]), xytext=(0, 8), textcoords="offset points",
                 ha="center", fontsize=11, color=TINTA2)
    axi.set_xticks([2018, 2022, 2026])
    axi.tick_params(labelsize=10.5)
fig.legend(handles=[plt.Line2D([], [], color=ROJO, lw=2.2, marker="o"), plt.Line2D([], [], color=NEGRO, ls="--", lw=1.1)],
           labels=["Huelguistas", "Afiliados 2026"], loc="upper right", ncol=2, fontsize=11.5)
guardar(fig, "g29_perfil_evolucion_2018_2026",
        "El retrato de quien hace huelga apenas cambia en edad y contrato; lo que cambia es dónde trabaja",
        FUENTE_S + " Incluye huelgas generales. 2018 deducido de las variaciones publicadas en diciembre de 2019 (sin datos de actividad). 2026: enero–octubre.")

# ---- heatmaps de actividad
cmap = LinearSegmentedColormap.from_list("bermellon", ["#ffffff", "#fbd9ce", "#f39a7f", ROJO, "#8c230d"])


def heat(tabla_, nombre, titular, fuente, nota, colnames):
    fig, ax = plt.subplots(figsize=(12, 5.4))
    fig.subplots_adjust(left=0.27, right=0.99, top=0.93, bottom=0.06)
    m = tabla_.values.astype(float)
    ax.imshow(m, cmap=cmap, vmin=0, vmax=45, aspect="auto")
    ax.grid(False)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    ax.set_xticks(range(len(colnames)), colnames)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(tabla_.index)), tabla_.index)
    ax.tick_params(length=0, labelsize=11)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            if v == v:
                ax.text(j, i, es(v, 0) if v >= 0.5 else "·", ha="center", va="center", fontsize=10.5,
                        color="white" if v > 25 else NEGRO)
    ax.set_xticks(np.arange(-.5, m.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-.5, m.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    guardar(fig, nombre, titular, fuente, nota)


orden = ga_ss[2026].sort_values(ascending=False).index
heat(ga_ss.loc[orden, list(range(2019, 2027))], "g30_actividad_ss_2019_2026",
     "Educación y sanidad desplazan al metal, la Administración y el transporte: pasan del 26 % de los huelguistas en 2019 al 64 % en 2026",
     FUENTE_S + " % de participantes (con huelgas generales) por grupo de divisiones de actividad. 2026: enero–octubre, CNAE 2025.",
     "La estadística no recoge la ocupación: la actividad de la empresa es la mejor aproximación a la profesión. "
     "No incluye funcionarios de Clases Pasivas (ingresados antes de 2011 en la AGE, Justicia, etc.).",
     [str(y) if y < 2026 else "2026*" for y in range(2019, 2027)])

gc = GA[GA.fuente == "Conflictos"].copy()
periodos = [(2009, 2013), (2014, 2018), (2019, 2022), (2023, 2026)]
filas_ = {}
for a, b in periodos:
    q = gc[gc.anio.between(a, b)]
    tot_ = q.groupby("anio").total.first().sum()
    filas_[f"{a}–{b}" if b < 2026 else f"{a}–2026*"] = q.groupby("grupo").participantes.sum() / tot_ * 100
tc = pd.DataFrame(filas_)
tc = tc.loc[tc.iloc[:, -1].sort_values(ascending=False).index]
heat(tc, "g31_actividad_conflictos_2009_2026",
     "En la estadística de conflictos el metal y el transporte pierden peso y la educación, la sanidad y la Administración lo ganan",
     FUENTE_C + " % de participantes en huelgas ordinarias por grupo de divisiones (CNAE-2009; CNAE 2025 en 2026). *2026: enero–agosto.",
     "Suma de participantes de cada periodo sobre el total del periodo. Desde 2017 no se recogen las huelgas de sector estatales.",
     list(tc.columns))
