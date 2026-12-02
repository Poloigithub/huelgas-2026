# Se ejecuta dentro de graficos.py tras graficos_sexo.py.
# (4) Rehace por periodos los gráficos más volátiles: g11, g13, g17, g18 (mismos identificadores).
# (1) Gráficos de tasas con afiliación como denominador: g35-g39.
import re as _re
from tabla import Hoja as _Hoja, norm as _nrm, num as _nm, esnum as _esn

C93 = pd.read_csv(os.path.join(SER, "26_conf_sectores_cnae93_1986_2008.csv")).set_index("anio")
S04 = pd.read_csv(os.path.join(SER, "04_sectores_conflictos_2000_2026.csv")).set_index("anio")
CONF = pd.read_csv(os.path.join(SER, "02_conflictos_anual_2000_2026.csv")).set_index("anio")
GAc = GA[GA.fuente == "Conflictos"].pivot(index="anio", columns="grupo", values="participantes")
TAS = pd.read_csv(os.path.join(SER, "24_tasas_huelga_2012_2026.csv"))
FUENTE_AFI = (" Denominador: afiliados por cuenta ajena (Régimen General y Minería del Carbón, sistemas especiales Agrario y "
              "de Empleados del Hogar y Mar por cuenta ajena), media de los datos a último día de cada mes (banco de series del MITES, "
              "Afiliación de trabajadores al Sistema de la Seguridad Social).")

# ---------------- participantes por actividad, 1986-2026 (CNAE-93 hasta 2008, CNAE-2009/2025 después)
filas_ = []
for y in range(1986, 2027):
    r = {"anio": y}
    for k in ("agrario", "industria", "construccion", "servicios", "educacion", "sanidad"):
        r[k] = C93.loc[y, f"participantes_{k}"] if y < 2000 else S04.loc[y, f"{k}_participantes"]
    if y <= 2008:
        for k in ("administracion", "metal", "transporte"):
            r[k] = C93.loc[y, f"participantes_{k}"]
    else:
        r["administracion"] = GAc.loc[y, "Administración pública"]
        r["metal"] = GAc.loc[y, "Metal y vehículos"]
        r["transporte"] = GAc.loc[y, "Transporte, logística y correos"]
    filas_.append(r)
ACT = pd.DataFrame(filas_).set_index("anio")
ACT["total"] = ACT[["agrario", "industria", "construccion", "servicios"]].sum(axis=1)
ACT.to_csv(os.path.join(SER, "28_conf_actividad_larga_1986_2026.csv"), float_format="%.0f")
PER = [(1986, 1990), (1991, 1995), (1996, 2000), (2001, 2005), (2006, 2010), (2011, 2015), (2016, 2020), (2021, 2026)]
etq_per = [f"{a}–{b}" if b < 2026 else f"{a}–2026*" for a, b in PER]
SHP = pd.DataFrame({e: ACT.loc[a:b].drop(columns="total").sum() / ACT.loc[a:b, "total"].sum() * 100
                    for e, (a, b) in zip(etq_per, PER)})
SHP.to_csv(os.path.join(SER, "29_conf_actividad_por_periodos.csv"), float_format="%.2f")

# ---- g11 (periodos) industria / construcción / servicios / agrario
fig, ax = nuevo()
ax.grid(axis="y", visible=False)
capas = [("servicios", "Servicios", ROJO), ("industria", "Industria", NEGRO), ("construccion", "Construcción", GRIS), ("agrario", "Agrario", GRIS_C)]
x_ = np.arange(len(etq_per)); base_ = np.zeros(len(etq_per))
for k, nom, col in capas:
    v = SHP.loc[k].values
    ax.bar(x_, v, bottom=base_, color=col, width=0.72, edgecolor="white", linewidth=2, label=nom)
    for xi, vi, b0 in zip(x_, v, base_):
        if vi >= 4:
            ax.text(xi, b0 + vi / 2, f"{vi:.0f}", ha="center", va="center", fontsize=11, color="white" if col in (ROJO, NEGRO, GRIS) else NEGRO)
    base_ += v
ax.set_xticks(x_, etq_per)
ax.set_ylim(0, 100)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.set_ylabel("% de participantes (huelgas ordinarias)")
ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=11.5)
fig.subplots_adjust(right=0.85)
guardar(fig, "g11_industria_servicios_2000_2026",
        f"La industria pasa de reunir la mitad de los huelguistas en 1991–1995 ({es(SHP.loc['industria', etq_per[1]])} %) a una cuarta parte en 2021–2026 ({es(SHP.loc['industria', etq_per[-1]])} %)",
        FUENTE_C + " Banco de series, fichero CNAE-93 (1986–1999); monografías (2000–2025); mensual de agosto de 2026. *2026: enero–agosto.",
        "Cada barra suma los participantes de todo el periodo, para que una sola huelga grande no distorsione la tendencia. "
        "CNAE-93 hasta 2008, CNAE-2009 de 2009 a 2025 y CNAE 2025 en 2026; los grandes sectores son comparables.")

# ---- g13 (periodos) actividad larga: mapa de calor
grupos_ = [("educacion", "Educación"), ("sanidad", "Sanidad y servicios sociales"), ("administracion", "Administración pública"),
           ("metal", "Metal y vehículos"), ("transporte", "Transporte"), ("construccion", "Construcción"), ("agrario", "Agrario")]
tabla13 = SHP.loc[[k for k, _ in grupos_]]
tabla13.index = [n for _, n in grupos_]
heat(tabla13, "g13_educacion_sanidad_conflictos_2000_2026",
     f"La educación pasa del {es(SHP.loc['educacion', etq_per[0]])} % de los huelguistas a finales de los ochenta al {es(SHP.loc['educacion', etq_per[-1]])} % en 2021–2026; el metal y la construcción pierden peso",
     FUENTE_C + " % de participantes en huelgas ordinarias de cada periodo. CNAE-93 (1986–2008): ramas de educación; sanitarias, veterinarias "
     "y servicios sociales; Administración pública; metalurgia a material de transporte; transporte y anexas. CNAE-2009/2025 (desde 2009): "
     "divisiones 85; 86–88; 84; 24–30 y 33; 49–53. *2026: enero–agosto.",
     "La equivalencia entre clasificaciones es aproximada en metal y transporte. Desde 2017 no se recogen las huelgas de sector estatales.",
     etq_per)

# ---- g17 (periodos) sector público
P2 = [(2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026)]
e2 = [f"{a}–{b}" if b < 2026 else f"{a}–2026*" for a, b in P2]
pubp, pubh, emph, secp = [], [], [], []
for a, b in P2:
    q = CONF.loc[a:b]
    pubp.append(q.pub_participantes.sum() / (q.priv_participantes + q.pub_participantes + q.mix_participantes).sum() * 100)
    pubh.append(q.pub_huelgas.sum() / (q.priv_huelgas + q.pub_huelgas + q.mix_huelgas).sum() * 100)
    emph.append(q.emp_huelgas.sum() / (q.huelgas - q.gen_huelgas).sum() * 100)
    secp.append(q.sec_participantes.sum() / (q.participantes - q.gen_participantes).sum() * 100)


def barras_pareadas(nombre, titular, fuente, nota, s1, l1, s2, l2, ylab, ymax=100):
    fig, ax = nuevo()
    ax.grid(axis="y")
    x2 = np.arange(len(e2))
    ax.bar(x2 - 0.19, s1, width=0.36, color=NEGRO, label=l1)
    ax.bar(x2 + 0.19, s2, width=0.36, color=ROJO, label=l2)
    for xi, a_, b_ in zip(x2, s1, s2):
        ax.text(xi - 0.19, a_ + 1, f"{a_:.0f}", ha="center", fontsize=11)
        ax.text(xi + 0.19, b_ + 1, f"{b_:.0f}", ha="center", fontsize=11, color=ROJO, fontweight="bold")
    ax.set_xticks(x2, e2)
    ax.set_ylim(0, ymax)
    ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
    ax.set_ylabel(ylab)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.subplots_adjust(top=0.90)
    guardar(fig, nombre, titular, fuente, nota)


barras_pareadas("g17_publico_2000_2026",
                f"El sector público pasa del {es(pubp[0])} % de los huelguistas en 2000–2004 al {es(pubp[-1])} % en 2023–2026, aunque solo convoca una de cada seis huelgas",
                FUENTE_C + " Sector público: Administraciones y empresas públicas. Denominador: privado + público + mixto. *2026: enero–agosto.",
                "Suma de cada periodo, para que una sola huelga grande no distorsione la tendencia.",
                pubh, "% de las huelgas", pubp, "% de los participantes", "Sector público, %", 80)
barras_pareadas("g18_empresa_sector_2000_2026",
                f"Más de nueve de cada diez huelgas son de empresa en todos los periodos; las de sector reúnen entre el {es(min(secp))} % y el {es(max(secp))} % de los participantes",
                FUENTE_C + " Huelgas ordinarias (sin generales). *2026: enero–agosto.",
                "Suma de cada periodo.", emph, "Huelgas de empresa: % de las huelgas", secp, "Huelgas de sector: % de los participantes", "%", 110)

# ---------------- (1) tasas
def tasa(dim, grupo, var="jornadas_por_1000"):
    q = TAS[(TAS.dimension == dim) & (TAS.grupo == grupo)].set_index("anio")[var]
    return q

# ---- g35 tasa total 2012-2026
ordi = tasa("Total", "Solo huelgas ordinarias"); tot_ = tasa("Total", "Total (ordinarias + generales)")
fig, ax = nuevo()
xs5 = ordi.index.values
ax.bar(xs5, ordi.values, color=[NEGRO] * (len(xs5) - 1) + [ROJO], width=0.7, edgecolor="white", label="Huelgas ordinarias")
ax.bar(xs5, (tot_ - ordi).values, bottom=ordi.values, color=GRIS_C, width=0.7, edgecolor="white", label="Huelgas generales")
for y_ in xs5:
    ax.text(y_, tot_[y_] + 2, es(tot_[y_], 0), ha="center", fontsize=10.5, color=TINTA2)
ax.set_ylabel("Jornadas no trabajadas por cada 1.000 afiliados")
ax.text(2026, -12, "ene–oct", ha="center", fontsize=10, color=TINTA2)
ax.set_ylim(0, 215)
ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.86))
hitos(ax, 2012, 2026)
guardar(fig, "g35_tasa_total_2012_2026",
        f"Sin contar las huelgas generales, la intensidad huelguística de 2026 ({es(ordi[2026], 1)} jornadas por 1.000 afiliados) ya supera la de 2012 ({es(ordi[2012], 1)})",
        FUENTE_S + " Jornadas de huelgas ordinarias (HUE-SS-E1) y generales (HUE-SS-E3)." + FUENTE_AFI + " 2026: enero–octubre.",
        "Calibración: con este denominador, la tasa de 2026 coincide con la oficial de HUE-SS-5 (77,53).")

# ---- g36 jóvenes por sexo: tasas
fig, axs = plt.subplots(1, 2, figsize=(12, 5.4))
fig.subplots_adjust(left=0.06, right=0.86, top=0.86, bottom=0.10, wspace=0.42)
for axi, (var, tit_) in zip(axs, (("participantes_por_100", "Participaciones por cada 100 afiliados"),
                                   ("jornadas_por_1000", "Jornadas por cada 1.000 afiliados"))):
    for sx, col in (("Mujeres", ROJO), ("Hombres", NEGRO)):
        for b, ls, lw in (("16-24", "-", 2.4), ("25-54", "--", 1.4)):
            s_ = tasa("Sexo y edad", f"{sx}, {b}", var)
            axi.plot(s_.index, s_.values, color=col, ls=ls, lw=lw, marker="o" if ls == "-" else None, ms=4.5, markeredgecolor="white")
            dy_ = (7 if sx == "Mujeres" else -7) if b == "16-24" else 0
            axi.annotate(f"{sx} {b.replace('-', '–')}", (s_.index[-1], s_.values[-1]), xytext=(6, dy_), textcoords="offset points",
                         va="center", fontsize=10.5, color=col, fontweight="bold" if ls == "-" else "normal")
    axi.set_title(tit_, fontsize=12.5, fontweight="bold", loc="left", color=NEGRO)
    axi.set_xticks([2018, 2020, 2022, 2024, 2026])
    axi.tick_params(labelsize=10.5)
    axi.set_ylim(0, None)
rj = [tasa("Sexo y edad", "Ambos sexos, 25-54", "participantes_por_100")[y] / tasa("Sexo y edad", "Ambos sexos, 16-24", "participantes_por_100")[y] for y in range(2018, 2027)]
guardar(fig, "g36_jovenes_tasas_por_sexo_2018_2026",
        f"Los menores de 25 hacen entre {es(min(rj), 0)} y {es(max(rj), 0)} veces menos huelga que los de 25 a 54; entre ellos, las chicas paran más a menudo que los chicos casi todos los años",
        FUENTE_S + " Participantes y jornadas por sexo y edad: HUE-SS-R1 (diciembre de 2019–2025, octubre de 2026; 2018 deducido), con huelgas generales."
        + FUENTE_AFI + " La afiliación por edad solo se publica en tramos de 16–19, 20–24, 25–54 y 55 y más.",
        "Participaciones: una persona que para en dos huelgas cuenta dos veces. Línea continua: 16–24 años; discontinua: 25–54.")

# ---- g37 tasa por actividad (2019-2025 con afiliación; 2026 con la tasa oficial de HUE-SS-6)
act = TAS[TAS.dimension == "Actividad"].pivot(index="grupo", columns="anio", values="jornadas_por_1000")
t6_ = _Hoja("hue_SS_10_26.xls", "HUE-SS-6")
j26, a26 = {}, {}
for r in t6_.filas:
    txt = [str(c).strip() for c in r if c not in (None, "") and not _esn(c)]
    v = [_nm(c) for c in r if _esn(c)]
    m = _re.match(r"^(\d{2})\b", _nrm(" ".join(txt))) if txt else None
    if m and len(v) >= 6:
        dv_ = int(m.group(1))
        j26[dv_] = v[4]; a26[dv_] = v[4] / v[5] * 1000 if v[5] else 0
_map = pd.read_csv(os.path.join(SER, "15_ss_participantes_division_2019_2026.csv")).drop_duplicates("division").groupby("grupo").division.apply(list)
for g_, divs in _map.items():
    if g_ in act.index:
        jj = sum(j26.get(d_, 0) for d_ in divs); aa = sum(a26.get(d_, 0) for d_ in divs)
        act.loc[g_, 2026] = jj / aa * 1000 if aa else np.nan
act = act.loc[act[2026].sort_values(ascending=False).index]
act.to_csv(os.path.join(SER, "30_tasas_actividad_2019_2026.csv"), float_format="%.1f")
lider = {y: act[y].idxmax() for y in act.columns}
n_metal = sum(1 for v in lider.values() if v == "Metal y vehículos")


def heat_tasa(tabla_, nombre, titular, fuente, nota, colnames, vmax=200):
    fig, ax = plt.subplots(figsize=(12, 5.4))
    fig.subplots_adjust(left=0.27, right=0.99, top=0.93, bottom=0.06)
    m_ = tabla_.values.astype(float)
    ax.imshow(np.clip(m_, 0, vmax), cmap=cmap, vmin=0, vmax=vmax, aspect="auto")
    ax.grid(False)
    for s_ in ax.spines.values():
        s_.set_visible(False)
    ax.set_xticks(range(len(colnames)), colnames); ax.xaxis.tick_top()
    ax.set_yticks(range(len(tabla_.index)), tabla_.index)
    ax.tick_params(length=0, labelsize=11)
    for i in range(m_.shape[0]):
        for j in range(m_.shape[1]):
            v = m_[i, j]
            if v == v:
                ax.text(j, i, es(v, 0), ha="center", va="center", fontsize=10.5, color="white" if v > vmax * 0.55 else NEGRO)
    ax.set_xticks(np.arange(-.5, m_.shape[1], 1), minor=True); ax.set_yticks(np.arange(-.5, m_.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2); ax.tick_params(which="minor", length=0)
    guardar(fig, nombre, titular, fuente, nota)


heat_tasa(act, "g37_tasa_actividad_2019_2026",
          f"En proporción a su plantilla, el metal es el sector más huelguístico en {n_metal} de los 8 años; la educación encabeza 2025"
          + (" y 2026" if lider.get(2026) == "Educación" else ""),
          FUENTE_S + " Jornadas no trabajadas por cada 1.000 afiliados de cada grupo de divisiones, con huelgas generales. 2019–2025: jornadas por división "
          "(HUE-SS-3-II y HUE-SS-II) y afiliación por división (Régimen General y Minería del Carbón y Mar; sin sistemas especiales). "
          "2026: jornadas y tasas oficiales por división (HUE-SS-6, CNAE 2025, enero–octubre).",
          "El color satura en 200. El grupo agrario no se calcula porque la afiliación por división no incluye el Sistema Especial Agrario.",
          [str(c) if c < 2026 else "2026*" for c in act.columns])

# ---- g38 Castellón: tasa frente a su entorno
fig, ax = nuevo()
series38 = [("Castellón", tasa("Provincia", "Castellón"), ROJO, 2.8, "-"), ("Valencia", tasa("Provincia", "Valencia"), GRIS, 1.6, "-"),
            ("Alicante", tasa("Provincia", "Alicante"), GRIS_C, 1.6, "-"),
            ("C. Valenciana", tasa("Comunidad autónoma", "C. Valenciana"), NEGRO, 1.6, "--"),
            ("España", tasa("Total", "Total (ordinarias + generales)").loc[2019:], NEGRO, 1.2, ":")]
for nom, s_, col, lw, ls in series38:
    ax.plot(s_.index, s_.values, color=col, lw=lw, ls=ls, marker="o" if ls == "-" else None, ms=5 if col == ROJO else 3.5, markeredgecolor="white")
# etiquetas al final, separadas al menos 11 unidades
etq38 = sorted([(s_.iloc[-1], nom, col) for nom, s_, col, _, _ in series38], reverse=True)
pos, ult = [], None
for v, nom, col in etq38:
    y_ = v if ult is None else min(v, ult - 11)
    pos.append((y_, v, nom, col)); ult = y_
for y_, v, nom, col in pos:
    ax.text(2026.25, y_, f"{nom}: {es(v, 1)}", va="center", fontsize=11.5, color=ROJO if col == ROJO else NEGRO,
            fontweight="bold" if col == ROJO else "normal")
ax.set_xlim(2018.7, 2028.6)
ax.set_ylabel("Jornadas no trabajadas por cada 1.000 afiliados")
cs_ = tasa("Provincia", "Castellón")
guardar(fig, "g38_castellon_tasa_2019_2026",
        f"Castellón estuvo por debajo de la media española en 2022, 2023 y 2025; en 2026 se dispara a {es(cs_[2026], 1)} jornadas por 1.000 afiliados, más del doble de la media",
        FUENTE_S + " Provincias desde 2022 (primer año con datos provinciales); comunidad y España desde 2019. Con huelgas generales." + FUENTE_AFI
        + " 2026: enero–octubre.")

# ---- g39 CCAA: tasa 2019-2026
cc_ = TAS[TAS.dimension == "Comunidad autónoma"].pivot(index="grupo", columns="anio", values="jornadas_por_1000")
cc_ = cc_.drop(index=[i for i in ("Ceuta", "Melilla") if i in cc_.index])
cc_ = cc_.loc[cc_.mean(axis=1).sort_values(ascending=False).index]
heat_tasa(cc_, "g39_tasa_ccaa_2019_2026",
          f"El País Vasco encabeza la intensidad huelguística en {sum(1 for y in cc_.columns if cc_[y].idxmax() == 'País Vasco')} de los 8 años; "
          f"de media le siguen {cc_.index[1]}, {cc_.index[2]} y {cc_.index[3]}",
          FUENTE_S + " Jornadas no trabajadas por cada 1.000 afiliados, con huelgas generales (HUE-SS-R3 de diciembre de 2019–2021, "
          "HUE-SS-III de 2022–2025 y HUE-SS-4 de 2026)." + FUENTE_AFI + " 2026: enero–octubre.",
          "Ordenadas por la media de 2019–2026. El color satura en 200.",
          [str(c) if c < 2026 else "2026*" for c in cc_.columns])

# ---- g40 ¿crece el sector o cambia quien hace huelga? (tasas por sector y descomposición)
TSP = pd.read_csv(os.path.join(SER, "32_tasas_sector_periodos.csv"))
DSC = pd.read_csv(os.path.join(SER, "33_descomposicion_sector.csv")).set_index("periodo")
pers = list(DSC.index)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.4))
fig.subplots_adjust(left=0.07, right=0.86, top=0.86, bottom=0.17, wspace=0.42)
xi = np.arange(len(pers))
for sec, col, nom in (("industria", NEGRO, "Industria"), ("servicios", ROJO, "Servicios"), ("construccion", GRIS, "Construcción")):
    v = TSP[TSP.sector == sec].set_index("periodo").loc[pers, "part_por_1000"].values
    a1.plot(xi, v, color=col, lw=2.2, marker="o", ms=4.5, markeredgecolor="white")
    a1.annotate(f"{nom}: {es(v[-1], 0)}", (xi[-1], v[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10.5,
                color=col if col != GRIS else NEGRO, fontweight="bold")
a1.set_yscale("log")
a1.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: es(v)))
a1.set_title("Participaciones en huelga por cada 1.000 afiliados\n(escala logarítmica)", fontsize=12, fontweight="bold", loc="left", color=NEGRO)
for nom, col, ls, lw in (("real", ROJO, "-", 2.6), ("solo_empleo", NEGRO, "--", 1.8), ("solo_tasas", GRIS, ":", 1.8)):
    v = DSC[nom].values
    a2.plot(xi, v, color=col, ls=ls, lw=lw, marker="o" if ls == "-" else None, ms=4.5, markeredgecolor="white")
    etq = {"real": "Real", "solo_empleo": "Solo cambia\nel empleo", "solo_tasas": "Solo cambian\nlas tasas"}[nom]
    a2.annotate(f"{etq}: {es(v[-1], 0)} %", (xi[-1], v[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10.5,
                color=col if col != GRIS else NEGRO, fontweight="bold" if nom == "real" else "normal")
a2.set_ylim(0, 100)
a2.yaxis.set_major_formatter(mt.FuncFormatter(pct))
a2.set_title("Peso de los servicios entre los huelguistas", fontsize=12, fontweight="bold", loc="left", color=NEGRO)
for ax_ in (a1, a2):
    ax_.set_xticks(xi, [p.replace("–", "–\n") for p in pers], fontsize=9.5)
    ax_.set_xlim(-0.3, len(pers) - 0.4)
guardar(fig, "g40_sector_tasas_descomposicion",
        f"El paso a los servicios se debe sobre todo al empleo: con las tasas de 1986–1990, el cambio de empleo los habría llevado al {es(DSC['solo_empleo'].iloc[-1])} % de los huelguistas ({es(DSC['real'].iloc[-1])} % real)",
        FUENTE_C + " Participantes en huelgas ordinarias (banco de series CNAE-93 hasta 1999; monografías 2000–2025) por cada 1.000 afiliados del Régimen "
        "General y Minería del Carbón del sector (banco de series de afiliación: AFI-2 por rama CNAE-93 hasta 2008, serie por sector CNAE-2009 desde 2009). Sin el sector agrario.",
        "«Solo cambia el empleo»: tasas de 1986–1990 y pesos reales en la afiliación. «Solo cambian las tasas»: pesos de 1986–1990 y tasas reales. "
        "Los funcionarios de Clases Pasivas no están en la afiliación, lo que sobrestima algo la tasa de los servicios, sobre todo antes de 2011.")

# ---- g41 barras apiladas: empleo, huelga esperada con las tasas de 1986-1990 y huelga real
SECS = [("servicios", "Servicios", ROJO), ("industria", "Industria", NEGRO), ("construccion", "Construcción", GRIS)]
pv41 = lambda col: TSP.pivot(index="periodo", columns="sector", values=col)
E41, R41, H41 = pv41("peso_afiliacion"), pv41("part_por_1000"), pv41("peso_huelguistas")
r0 = R41.loc[pers[0]]
CF41 = E41 * r0; CF41 = CF41.div(CF41.sum(axis=1), axis=0) * 100
sel = ["1986–1990", "1996–2000", "2006–2010", "2021–2025"]
tipos = [("Empleo", E41), ("Esperado", CF41), ("Real", H41)]
fig, ax = plt.subplots(figsize=(12, 5.4))
fig.subplots_adjust(left=0.07, right=0.80, top=0.93, bottom=0.16)
ax.grid(axis="y", visible=False)
w41, xs41, xt, xl = 0.78, [], [], []
pos = 0
for p in sel:
    for k, (nom, M) in enumerate(tipos):
        base_ = 0
        for sec, nsec, col in SECS:
            v = M.loc[p, sec]
            ax.bar(pos, v, bottom=base_, width=w41, color=col, edgecolor="white", linewidth=1.5)
            if v >= 5:
                ax.text(pos, base_ + v / 2, f"{v:.0f}", ha="center", va="center", fontsize=10.5, color="white")
            base_ += v
        xt.append(pos); xl.append(nom)
        pos += 1
    ax.text(pos - 2, -9, p, ha="center", va="top", fontsize=12.5, fontweight="bold", color=NEGRO, transform=ax.transData, clip_on=False)
    pos += 0.8
ax.set_xticks(xt, xl, fontsize=10.5, color=TINTA2)
ax.tick_params(axis="x", length=0)
ax.set_ylim(0, 100)
ax.set_xlim(-0.7, pos - 1.1)
ax.yaxis.set_major_formatter(mt.FuncFormatter(pct))
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in SECS], labels=[n for _, n, _ in SECS],
          loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=12)
ax.text(1.01, 0.66, "Cada barra suma 100 %.\n\nEmpleo: reparto de\nlos afiliados.\n\nEsperado: reparto de\nlos huelguistas si cada\nsector mantuviera su\ntasa de huelga de\n1986–1990.\n\nReal: reparto real\nde los huelguistas.\n\nSi «Esperado» se parece\na «Real», el cambio\nse debe al empleo.", transform=ax.transAxes,
        fontsize=10, color=TINTA2, va="top")
guardar(fig, "g41_sector_empleo_barras",
        f"Con las tasas de 1986–1990, el crecimiento del empleo habría llevado a los servicios al {es(CF41.loc[sel[-1], 'servicios'])} % de los huelguistas; el resto hasta el {es(H41.loc[sel[-1], 'servicios'])} % lo deja la construcción, que casi no hace huelga",
        FUENTE_C + " Huelgas ordinarias, sin el sector agrario. Empleo: afiliados del Régimen General y Minería del Carbón por sector (banco de series del MITES). "
        "Barra central: se aplica a cada sector su tasa de huelga de 1986–1990 (industria 237, construcción 240 y servicios 116 participaciones por 1.000 afiliados) "
        "sobre el empleo de cada periodo.",
        "Lectura: en 2021–2025 la industria tiene entre los huelguistas el peso que le corresponde por su empleo (24 % real, 23 % esperado); la construcción, el 1 % en vez del 10 %.")
