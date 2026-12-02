"""Tasas de huelga por grupo con denominadores de afiliación (banco de series MITES, ESTADISTICA=60).

Denominador = afiliados por cuenta ajena: Régimen General y Minería del Carbón + Sistema Especial Agrario
+ Sistema Especial de Empleados del Hogar + Mar (cuenta ajena; en el cruce sexo-edad, Mar total).
Media anual de los datos a último día de cada mes (2026: enero-octubre, como la estadística de huelgas).

Salidas:
  series/23_afiliacion_medias_anuales.csv
  series/24_tasas_huelga_2012_2026.csv   (dimension, grupo, anio, participantes, jornadas, afiliados,
                                          jornadas_por_1000, participantes_por_100)
  series/25_calibracion_tasas_2026.csv   (tasa propia frente a la oficial HUE-SS-5/SS-6)
"""
import os, re, sys, unicodedata
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from leer_html import filas as html_filas
from tabla import Hoja, norm, num, esnum
from leer import BASE

A = os.path.join(BASE, "datos", "afiliacion")
S = os.path.join(BASE, "series")
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def largo(path, niveles):
    """Tabla HTML -> DataFrame largo (anio, mes, nivel_1..n, valor)."""
    F = html_filas(path)
    datos = [r for r in F if re.fullmatch(r"\d{4}", r[0] or "")]
    ncol = len(datos[0])
    cab = [r for r in F if len(r) == ncol and not re.fullmatch(r"\d{4}", r[0] or "")]
    cab = cab[-niveles:]
    out = []
    for r in datos:
        for j in range(2, ncol):
            v = r[j].replace(".", "")
            if v in ("", "-"):
                continue
            out.append([int(r[0]), MESES.index(norm(r[1])) + 1] + [c[j] for c in cab] + [float(v)])
    return pd.DataFrame(out, columns=["anio", "mes"] + [f"n{i+1}" for i in range(niveles)] + ["valor"])


def media(df, claves, hasta_mes=None):
    q = df if hasta_mes is None else df[(df.anio < 2026) | (df.mes <= hasta_mes)]
    g = q.groupby(["anio"] + claves).agg(afiliados=("valor", "mean"), meses=("mes", "nunique")).reset_index()
    return g


# ------------------------------------------------------------------ denominadores
reg = largo(os.path.join(A, "regimenes_2012_2026.htm"), 1)
CA = ["Régimen General y Minería del Carbón", "Régimen/Sistema Especial Agrario (cuenta ajena)",
      "Régimen/Sistema Especial de Empleados del Hogar (cuenta ajena)", "Régimen Especial de Trabajadores del Mar (cuenta ajena)"]
reg = reg[reg.n1.isin(CA)]
den_total = media(reg.groupby(["anio", "mes"]).valor.sum().reset_index().assign(n1="Cuenta ajena"), ["n1"], 10)

se = largo(os.path.join(A, "sexo_edad_2018_2026.htm"), 3)        # n1 sexo, n2 régimen, n3 edad
se = se[se.n2 != "TOTAL"]
se = se.groupby(["anio", "mes", "n1", "n3"]).valor.sum().reset_index()
den_se = media(se, ["n1", "n3"], 10)

pv = pd.concat([largo(os.path.join(A, f"provincia_{r}_2019_2026.htm"), 1) for r in (936, 938, 941, 945)])
pv = pv.groupby(["anio", "mes", "n1"]).valor.sum().reset_index()
den_pv = media(pv, ["n1"], 10)

dv = pd.concat([largo(os.path.join(A, f"division_{r}_2019_2025.htm"), 1) for r in (936, 944)])
dv = dv.groupby(["anio", "mes", "n1"]).valor.sum().reset_index()
den_dv = media(dv, ["n1"])

pd.concat([den_total.assign(cruce="total"), den_se.assign(cruce="sexo_edad"), den_pv.assign(cruce="provincia"),
           den_dv.assign(cruce="division")]).to_csv(os.path.join(S, "23_afiliacion_medias_anuales.csv"), index=False, float_format="%.1f")

# ------------------------------------------------------------------ numeradores
ss = pd.read_csv(os.path.join(S, "06_ss_ordinarias_contrato_2012_2026.csv")).set_index("anio")
gen = pd.read_csv(os.path.join(S, "07_ss_huelgas_generales_2012_2026.csv"))
gen = gen[gen.convocatoria == "TOTAL"].set_index("anio")
cr = pd.read_csv(os.path.join(S, "20_ss_cruces_sexo_2018_2026.csv"))
cr["cat"] = cr.categoria.map(norm)

filas = []


def add(dim, grupo, y, p, j, a):
    filas.append([dim, grupo, y, p, j, a, j / a * 1000 if a else None, p / a * 100 if a else None])


for y in range(2012, 2027):
    a = den_total[den_total.anio == y].afiliados.iloc[0]
    add("Total", "Total (ordinarias + generales)", y, ss.loc[y, "part_total"] + gen.loc[y, "part_total"],
        ss.loc[y, "jorn_total"] + gen.loc[y, "jorn_total"], a)
    add("Total", "Solo huelgas ordinarias", y, ss.loc[y, "part_total"], ss.loc[y, "jorn_total"], a)

BANDAS = {"16-24": ["de 16 a 19 anos", "de 20 a 24 anos"],
          "25-54": ["de 25 a 29 anos", "de 30 a 34 anos", "de 35 a 39 anos", "de 40 a 44 anos", "de 45 a 49 anos", "de 50 a 54 anos"],
          "55+": ["de 55 a 59 anos", "de 60 a 64 anos", "de 65 y mas anos"]}
DEN_B = {"16-24": ["De 16-19 años", "De 20-24 años"], "25-54": ["De 25-54 años"], "55+": ["De 55 y más años"]}
SEXO = {"total": "TOTAL", "hombres": "Varones", "mujeres": "Mujeres"}
for y in range(2018, 2027):
    q = cr[(cr.anio == y) & (cr.hoja == "HUE-SS-R1")]
    for sx, den_sx in SEXO.items():
        for b, cats in list(BANDAS.items()) + [("Todas", None)]:
            if cats is None:
                p = q[(q.cat == "total") & (q.variable == "participantes")][sx].sum()
                j = q[(q.cat == "total") & (q.variable == "jornadas")][sx].sum()
                a = den_se[(den_se.anio == y) & (den_se.n1 == den_sx) & (den_se.n3 == "TOTAL")].afiliados.sum()
            else:
                p = q[q.cat.isin(cats) & (q.variable == "participantes")][sx].sum()
                j = q[q.cat.isin(cats) & (q.variable == "jornadas")][sx].sum()
                a = den_se[(den_se.anio == y) & (den_se.n1 == den_sx) & (den_se.n3.isin(DEN_B[b]))].afiliados.sum()
            add("Sexo y edad", f"{ {'total':'Ambos sexos','hombres':'Hombres','mujeres':'Mujeres'}[sx] }, {b if b!='Todas' else 'todas las edades'}".replace("{ ", "").replace(" }", ""), y, p, j, a)

# provincias y CCAA (participantes y jornadas SS por provincia: 2022-2026; CCAA: 2019-2026)
st = pd.read_csv(os.path.join(S, "11_ss_territorio_2019_2026.csv"))


def clave(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


PROV_COD = {}
for k in den_pv.n1.unique():
    m = re.match(r"(\d\d)-(.*)", k)
    if m:
        PROV_COD[m.group(2).strip()] = k
CCAA_PROV = {"Andalucía": [4, 11, 14, 18, 21, 23, 29, 41], "Aragón": [22, 44, 50], "Asturias": [33], "Baleares": [7],
             "Canarias": [35, 38], "Cantabria": [39], "Castilla-La Mancha": [2, 13, 16, 19, 45],
             "Castilla y León": [5, 9, 24, 34, 37, 40, 42, 47, 49], "Cataluña": [8, 17, 25, 43],
             "C. Valenciana": [3, 12, 46], "Extremadura": [6, 10], "Galicia": [15, 27, 32, 36], "Madrid": [28],
             "Murcia": [30], "Navarra": [31], "País Vasco": [1, 20, 48], "La Rioja": [26], "Ceuta": [51], "Melilla": [52]}
cod = lambda n: [k for k in den_pv.n1.unique() if k.startswith(f"{n:02d}-")][0]
PROV_SEL = {"Castellón": 12, "Valencia": 46, "Alicante": 3, "Álava": 1, "Gipuzkoa": 20, "Bizkaia": 48}
for y in range(2019, 2027):
    for c_, provs in CCAA_PROV.items():
        a = den_pv[(den_pv.anio == y) & den_pv.n1.isin([cod(n) for n in provs])].afiliados.sum()
        x = st[(st.anio == y) & (st.nivel == "ccaa") & (st.territorio == c_)]
        if len(x) and a:
            add("Comunidad autónoma", c_, y, x.participantes.iloc[0], x.jornadas.iloc[0], a)
    for p_, n in PROV_SEL.items():
        a = den_pv[(den_pv.anio == y) & (den_pv.n1 == cod(n))].afiliados.sum()
        x = st[(st.anio == y) & (st.nivel == "provincia") & (st.territorio == p_)]
        if len(x) and a:
            add("Provincia", p_, y, x.participantes.iloc[0], x.jornadas.iloc[0], a)

# actividad: participantes y jornadas SS por división (2019-2025) agrupadas
GR = pd.read_csv(os.path.join(S, "15_ss_participantes_division_2019_2026.csv"))
jdiv = {}
for y in range(2019, 2026):
    if y <= 2021:
        t, pick = Hoja(f"hue_SS_12_{y-2000}.xls", "HUE-SS-3-II"), -1
    else:
        t, pick = Hoja(y, "HUE-SS-II"), 1
    for r in t.filas:
        txt = [str(c).strip() for c in r if c not in (None, "") and not esnum(c)]
        v = [num(c) for c in r if esnum(c)]
        m = re.match(r"^(\d{2})\b", norm(" ".join(txt))) if txt else None
        if m and v:
            # dic. 2019-2021: solo columnas mensuales -> suma de los 12 meses; monografías: columna de jornadas
            jdiv[(y, int(m.group(1)))] = sum(v) if y <= 2021 else v[pick]
GR = GR[GR.anio <= 2025].copy()
GR["jornadas"] = [jdiv.get((y, d)) for y, d in zip(GR.anio, GR.division)]
den_dv["division"] = den_dv.n1.str.extract(r"^(\d{2})\.").astype(float)
for (y, g), q in GR.groupby(["anio", "grupo"]):
    a = den_dv[(den_dv.anio == y) & den_dv.division.isin(q.division)].afiliados.sum()
    if g in ("Agrario",):
        continue   # el denominador por división no incluye el Sistema Especial Agrario
    add("Actividad", g, y, q.participantes.sum(), q.jornadas.sum(), a)

T = pd.DataFrame(filas, columns=["dimension", "grupo", "anio", "participantes", "jornadas", "afiliados", "jornadas_por_1000", "participantes_por_100"])
T.to_csv(os.path.join(S, "24_tasas_huelga_2012_2026.csv"), index=False, float_format="%.3f")

# ------------------------------------------------------------------ calibración 2026 frente a la tasa oficial (HUE-SS-5)
tas = pd.read_csv(os.path.join(S, "12_ss_tasas_por_1000_afiliados_2026.csv")).set_index("categoria")
cal = []
for propia, oficial in [("Total (ordinarias + generales)", "TOTAL"), ("Hombres, todas las edades", "Hombres"),
                        ("Mujeres, todas las edades", "Mujeres"), ("Castellón", "Castellón"), ("Álava", "Araba/Álava"),
                        ("Gipuzkoa", "Guipúzcoa"), ("Valencia", "Valencia"), ("País Vasco", "PAÍS VASCO"), ("Madrid", "MADRID (COMUNIDAD DE)")]:
    x = T[(T.anio == 2026) & (T.grupo == propia)]
    if len(x):
        o = tas.loc[oficial, "jornadas_por_1000_afiliados"]
        cal.append([propia, x.jornadas_por_1000.iloc[0], o, (x.jornadas_por_1000.iloc[0] / o - 1) * 100])
C = pd.DataFrame(cal, columns=["grupo", "tasa_propia", "tasa_oficial", "diferencia_pct"])
C.to_csv(os.path.join(S, "25_calibracion_tasas_2026.csv"), index=False, float_format="%.2f")
print(C.round(2).to_string())
print(T[T.dimension == "Sexo y edad"].pivot(index="grupo", columns="anio", values="jornadas_por_1000").round(1).to_string())
print(T[T.dimension == "Sexo y edad"].pivot(index="grupo", columns="anio", values="participantes_por_100").round(2).to_string())
