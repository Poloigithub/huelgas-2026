"""¿El paso de la huelga de la industria a los servicios se debe a que ha crecido el empleo en servicios
o a que ha cambiado quién hace huelga?  Tasas de huelga por gran sector, 1986-2025, y descomposición.

Numerador: participantes y jornadas en huelgas ordinarias por gran sector (conflictos desarrollados):
  fichero CNAE-93 del banco de series (1986-1999) y monografías (2000-2025)  -> series/28.
Denominador: afiliados del Régimen General y Minería del Carbón por sector (media anual de datos mensuales):
  1986-2008: banco de series, fichero CNAE-93 (60.xls, hoja AFI-2, por rama, agregada a sector);
  2009-2025: banco de series, estadística 60, «Regímenes y sector de actividad», régimen 936 (CNAE-2009).
Se excluye el sector agrario: sus asalariados estuvieron fuera del Régimen General hasta 2012 (Régimen Especial
Agrario) y su peso en la huelga es mínimo.

Salidas: series/31_afiliacion_rg_sector_1986_2025.csv, series/32_tasas_sector_periodos.csv,
         series/33_descomposicion_sector.csv"""
import os, re, sys
import xlrd
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from leer import BASE
from leer_html import filas as html_filas
from tabla import norm

A = os.path.join(BASE, "datos", "afiliacion")
S = os.path.join(BASE, "series")
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def sector_de_rama(r):
    """Ramas CNAE-93 -> grandes sectores (C, D y E de la CNAE-93 = industria, incluidas energía y agua)."""
    r = norm(r)
    if re.search(r"^(agricultura|silvicultura|pesca)", r):
        return "agrario"
    if r == "construccion":
        return "construccion"
    if re.search(r"^(venta y reparacion|alquiler)", r):          # comercio de vehículos y alquiler: servicios
        return "servicios"
    if re.search(r"^(extraccion|industria|fabricacion|metalurgia|coquerias|construccion de maquinaria|reciclaje|produccion y distribucion|distribucion y depuracion de agua)", r):
        return "industria"
    return "servicios"


# ---------- 1986-2008: AFI-2 por rama (CNAE-93)
wb = xlrd.open_workbook(os.path.join(A, "60_CNAE93.xls"))
sh = wb.sheet_by_name("2")
cab = sh.row_values(7)
ramas = {j: c for j, c in enumerate(cab) if j >= 3 and str(c).strip()}
filas, y = [], None
for i in range(8, sh.nrows):
    r = sh.row_values(i)
    if isinstance(r[0], float) and r[0] > 1900:
        y = int(r[0])
    mes = str(r[1]).strip().lower()
    if y and mes in MESES:
        tot = r[2]
        agg = {"total": tot}
        for j, nom in ramas.items():
            s = sector_de_rama(nom)
            agg[s] = agg.get(s, 0) + (r[j] or 0)
        filas.append({"anio": y, "mes": MESES.index(mes) + 1, **agg})
afi2 = pd.DataFrame(filas)
asign = {nom: sector_de_rama(nom) for nom in ramas.values()}
afi2_anual = afi2.groupby("anio").mean(numeric_only=True).drop(columns="mes")

# ---------- 1995-2025: serie actual por sector (régimen 936)
F = html_filas(os.path.join(A, "sector_936_1995_2025.htm"))
dat = [r for r in F if re.fullmatch(r"\d{4}", r[0] or "")]
ncol = len(dat[0])
cabs = [r for r in F if len(r) == ncol and not re.fullmatch(r"\d{4}", r[0] or "")]
nombres = [norm(c) for c in cabs[-1]]
mapa = {"total": "total", "agrario": "agrario", "industria": "industria", "construccion": "construccion", "servicios": "servicios"}
rows = []
for r in dat:
    d = {"anio": int(r[0])}
    for j in range(2, ncol):
        k = mapa.get(nombres[j])
        if k:
            d[k] = float(r[j].replace(".", "")) if r[j] not in ("", "-") else None
    rows.append(d)
act_anual = pd.DataFrame(rows).groupby("anio").mean()

# ---------- contraste en el solape 1995-2008
cmp_ = pd.DataFrame({f"{k}_afi2": afi2_anual.loc[1995:2008, k] for k in ("industria", "construccion", "servicios", "total")})
for k in ("industria", "construccion", "servicios", "total"):
    cmp_[f"{k}_actual"] = act_anual.loc[1995:2008, k]
    cmp_[f"{k}_dif_pct"] = (cmp_[f"{k}_afi2"] / cmp_[f"{k}_actual"] - 1) * 100
print("Contraste AFI-2 (CNAE-93) frente a serie actual, diferencia %:")
print(cmp_[[c for c in cmp_.columns if c.endswith("dif_pct")]].round(1).to_string())

# ---------- serie empalmada: CNAE-93 hasta 2008 (como el numerador), CNAE-2009 desde 2009
af = pd.concat([afi2_anual.loc[1986:2008, ["industria", "construccion", "servicios", "agrario", "total"]],
                act_anual.loc[2009:2025, ["industria", "construccion", "servicios", "agrario", "total"]]])
af["no_agrario"] = af.industria + af.construccion + af.servicios
af.to_csv(os.path.join(S, "31_afiliacion_rg_sector_1986_2025.csv"), float_format="%.0f", index_label="anio")

# ---------- numerador: participantes y jornadas por sector (huelgas ordinarias)
c93 = pd.read_csv(os.path.join(S, "26_conf_sectores_cnae93_1986_2008.csv")).set_index("anio")
s04 = pd.read_csv(os.path.join(S, "04_sectores_conflictos_2000_2026.csv")).set_index("anio")
num = pd.DataFrame(index=range(1986, 2026))
for k in ("industria", "construccion", "servicios"):
    num[f"part_{k}"] = [c93.loc[y, f"participantes_{k}"] if y < 2000 else s04.loc[y, f"{k}_participantes"] for y in num.index]
    num[f"jorn_{k}"] = [c93.loc[y, f"jornadas_{k}"] if y < 2000 else s04.loc[y, f"{k}_jornadas"] for y in num.index]

PER = [(1986, 1990), (1991, 1995), (1996, 2000), (2001, 2005), (2006, 2010), (2011, 2015), (2016, 2020), (2021, 2025)]
SEC = ("industria", "construccion", "servicios")
out = []
for a, b in PER:
    e = af.loc[a:b]
    n = num.loc[a:b]
    afs = {k: e[k].sum() for k in SEC}          # afiliados-año
    tot_af = sum(afs.values())
    p = {k: n[f"part_{k}"].sum() for k in SEC}
    j = {k: n[f"jorn_{k}"].sum() for k in SEC}
    tot_p, tot_j = sum(p.values()), sum(j.values())
    for k in SEC:
        out.append({"periodo": f"{a}–{b}", "sector": k,
                    "peso_afiliacion": afs[k] / tot_af * 100,
                    "peso_huelguistas": p[k] / tot_p * 100,
                    "peso_jornadas": j[k] / tot_j * 100,
                    "part_por_1000": p[k] / afs[k] * 1000,
                    "jorn_por_1000": j[k] / afs[k] * 1000,
                    "indice_part": (p[k] / tot_p) / (afs[k] / tot_af)})
T = pd.DataFrame(out)
T.to_csv(os.path.join(S, "32_tasas_sector_periodos.csv"), index=False, float_format="%.3f")

# ---------- descomposición del peso de los servicios entre los huelguistas
# peso_s = r_s * e_s / sum_k r_k * e_k   (r: tasa, e: peso en la afiliación)
piv = lambda col: T.pivot(index="periodo", columns="sector", values=col).loc[[f"{a}–{b}" for a, b in PER]]
r = piv("part_por_1000"); e = piv("peso_afiliacion")
base = r.index[0]
peso = lambda rr, ee: (rr * ee).div((rr * ee).sum(axis=1), axis=0) * 100
D = pd.DataFrame({
    "real": peso(r, e)["servicios"],
    "solo_empleo": peso(pd.DataFrame([r.loc[base]] * len(r), index=r.index), e)["servicios"],   # tasas de 1986-1990, empleo real
    "solo_tasas": peso(r, pd.DataFrame([e.loc[base]] * len(e), index=e.index))["servicios"],    # empleo de 1986-1990, tasas reales
    "peso_afiliacion_servicios": e["servicios"],
    "tasa_servicios": r["servicios"], "tasa_industria": r["industria"], "tasa_construccion": r["construccion"],
    "ratio_industria_servicios": r["industria"] / r["servicios"],
})
D.to_csv(os.path.join(S, "33_descomposicion_sector.csv"), float_format="%.3f", index_label="periodo")
pd.set_option("display.width", 200)
print("\nTasas y pesos por periodo:")
print(T.pivot(index="periodo", columns="sector", values=["peso_afiliacion", "peso_huelguistas", "part_por_1000", "jorn_por_1000"]).loc[D.index].round(1).to_string())
print("\nDescomposición del peso de los servicios entre los huelguistas (sin agrario):")
print(D.round(1).to_string())
print("\nRamas asignadas a cada sector (CNAE-93):")
for s_ in ("industria", "construccion", "servicios", "agrario"):
    print(s_, ":", "; ".join(k[:40] for k, v in asign.items() if v == s_))

# ---------- contraste con la Seguridad Social (2012-2025): incluye las huelgas de sector estatales
ss = pd.read_csv(os.path.join(S, "08_ss_ordinarias_sector_2012_2026.csv")).set_index("anio")
PS = [(2012, 2015), (2016, 2020), (2021, 2025)]
cs = []
for a, b in PS:
    p, e = ss.loc[a:b], af.loc[a:b]
    fila = {"periodo": f"{a}–{b}"}
    for k in SEC:
        fila[f"part_por_1000_{k}"] = p[f"part_{k}"].sum() / e[k].sum() * 1000
        fila[f"jorn_por_1000_{k}"] = p[f"jorn_{k}"].sum() / e[k].sum() * 1000
    fila["ratio_part_industria_servicios"] = fila["part_por_1000_industria"] / fila["part_por_1000_servicios"]
    fila["ratio_jorn_industria_servicios"] = fila["jorn_por_1000_industria"] / fila["jorn_por_1000_servicios"]
    cs.append(fila)
CS = pd.DataFrame(cs)
CS.to_csv(os.path.join(S, "34_tasas_sector_ss_2012_2025.csv"), index=False, float_format="%.3f")
print("\nSeguridad Social (huelgas ordinarias, con huelgas de sector estatales):")
print(CS.round(2).to_string(index=False))
