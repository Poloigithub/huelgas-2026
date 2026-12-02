"""Comprueba las series extraídas contra las cifras verificadas y controles internos."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from leer import BASE

S = os.path.join(BASE, "series")
fallos, avisos = [], []


def leer(n):
    with open(os.path.join(S, n)) as fh:
        return list(csv.DictReader(fh))


def f(x):
    return float(x) if x not in ("", None) else 0.0


def igual(que, a, b, tol=0.5):
    if abs(a - b) > tol:
        fallos.append(f"{que}: extraído {a} ≠ esperado {b}")


def cerca(que, a, b, rel=0.02):
    if b and abs(a - b) / abs(b) > rel:
        avisos.append(f"{que}: {a:,.0f} frente a {b:,.0f} ({(a-b)/b*100:+.1f} %)")


# --- verificados: jornadas SS ordinarias
ss = {int(r["anio"]): r for r in leer("06_ss_ordinarias_contrato_2012_2026.csv")}
for y, j in {2012: 758866, 2013: 538467, 2014: 239208, 2015: 274577, 2016: 216837, 2017: 291776,
             2018: 355697, 2019: 337399, 2020: 236410, 2021: 471263, 2022: 627967, 2023: 504984,
             2024: 536146, 2025: 693698, 2026: 1375596}.items():
    igual(f"SS jornadas {y}", f(ss[y]["jorn_total"]), j)
gen = [r for r in leer("07_ss_huelgas_generales_2012_2026.csv") if r["convocatoria"] == "TOTAL"]
g26 = [r for r in gen if r["anio"] == "2026"][0]
igual("SS 2026 jornadas con generales", f(ss[2026]["jorn_total"]) + f(g26["jorn_total"]), 1445751)
igual("SS 2026 participantes con generales", f(ss[2026]["part_total"]) + f(g26["part_total"]), 597271)
g25 = [r for r in gen if r["anio"] == "2025"][0]
igual("SS 2025 participantes con generales", f(ss[2025]["part_total"]) + f(g25["part_total"]), 443558)

# --- verificados: conflictos 2025
c = {int(r["anio"]): r for r in leer("02_conflictos_anual_2000_2026.csv")}
r = c[2025]
igual("conf 2025 huelgas", f(r["huelgas"]), 648)
igual("conf 2025 participantes", f(r["participantes"]), 329636)
igual("conf 2025 jornadas", f(r["jornadas"]), 709771)
igual("conf 2025 % empresa", round(f(r["emp_huelgas"]) / f(r["huelgas"]) * 100), 91)
igual("conf 2025 % part. sector", round(f(r["sec_participantes"]) / f(r["participantes"]) * 100), 79)
igual("conf 2025 % acuerdo", round(f(r["acu_huelgas"]) / f(r["term_huelgas"]) * 100), 22)
conv = {(int(x["anio"]), x["convocante"]): x for x in leer("03_convocantes_2000_2025.csv")}
for org, (h, p) in {"comites": (40.6, 9.5), "CCOO": (14.4, 52.0), "UGT": (11.0, 48.5), "CGT": (7.6, 25.7),
                    "ELA": (12.4, 5.3), "CIG": (5.1, 2.4)}.items():
    x = conv[(2025, org)]
    igual(f"convocante 2025 {org} %h", round(f(x["pct_huelgas"]), 1), h, 0.06)
    igual(f"convocante 2025 {org} %p", round(f(x["pct_participantes"]), 1), p, 0.06)

# --- verificados: perfil SS
per = {int(r["anio"]): r for r in leer("09_ss_perfil_2019_2026.csv")}
p26, p25 = per[2026], per[2025]
igual("2026 % mujeres", round(f(p26["part_mujeres"]) / f(p26["part_total"]) * 100, 1), 61.6, 0.06)
e3049 = sum(f(p26[k]) for k in ("edad_30_a_34", "edad_35_a_39", "edad_40_a_44", "edad_45_a_49"))
igual("2026 % 30-49", round(e3049 / f(p26["part_total"]) * 100), 60)
igual("2026 % indef. completa", round(f(p26["contr_indef_completa"]) / f(p26["part_total"]) * 100), 71)
igual("2026 % temp. completa", round(f(p26["contr_temp_completa"]) / f(p26["part_total"]) * 100), 15)
igual("2026 % españoles", round(f(p26["espanoles"]) / f(p26["part_total"]) * 100), 87)
igual("2025 participantes", f(p25["part_total"]), 443558)
igual("2025 % mujeres", round(f(p25["part_mujeres"]) / f(p25["part_total"]) * 100, 1), 55.9, 0.06)
igual("2025 % indef. completa", round(f(p25["contr_indef_completa"]) / f(p25["part_total"]) * 100), 69)
igual("2025 % temp. completa", round(f(p25["contr_temp_completa"]) / f(p25["part_total"]) * 100), 19)
tas = {(r["grupo"], r["categoria"]): r for r in leer("12_ss_tasas_por_1000_afiliados_2026.csv")}
tt = [r for k, r in tas.items() if k[1] == "TOTAL"][0]
igual("2026 tasa media", round(f(tt["jornadas_por_1000_afiliados"]), 1), 77.5, 0.06)
mu = [r for k, r in tas.items() if k[1] == "Mujeres"][0]
igual("2026 % mujeres entre afiliados", round(f(mu["pct_entre_afiliados"]), 1), 49.1, 0.06)
tc = [r for k, r in tas.items() if k[1].startswith("Temporal Tiempo Completo")][0]
igual("2026 % temporal TC entre afiliados", round(f(tc["pct_entre_afiliados"]), 1), 8.4, 0.06)
for prov, t in {"Castellón": 188.9, "Álava": 382.4, "Gipuzkoa": 251.0}.items():
    x = [r for k, r in tas.items() if k[1].lower().startswith(prov.lower()[:5]) or
         (prov == "Álava" and "araba" in k[1].lower()) or (prov == "Gipuzkoa" and ("gipuz" in k[1].lower() or "guip" in k[1].lower()))]
    if not x:
        fallos.append(f"tasa {prov}: no encontrada")
    else:
        igual(f"tasa {prov}", round(f(x[0]["jornadas_por_1000_afiliados"]), 1), t, 0.06)
provs = [r for r in tas.values() if r["grupo"].startswith("COMUNIDADES") and not r["categoria"].isupper()]
rank = sorted(provs, key=lambda r: -f(r["jornadas_por_1000_afiliados"]))
pos = [i for i, r in enumerate(rank) if r["categoria"].startswith("Castell")]
igual("ranking Castellón", (pos[0] + 1) if pos else -1, 3)

# --- verificados: educación y sanidad 2026 (SS)
ed = {int(r["anio"]): r for r in leer("10_ss_educacion_sanidad_2019_2026.csv")}
igual("2026 % educación", round(f(ed[2026]["part_85_educacion"]) / f(ed[2026]["part_total"]) * 100), 45)
san = (f(ed[2026]["part_86_sanitarias"]) + f(ed[2026]["part_87_residencias"]) + f(ed[2026]["part_88_serv_sociales"]))
if round(san / f(ed[2026]["part_total"]) * 100) != 19:
    avisos.append(f"2026 sanidad: div. 86 = {f(ed[2026]['part_86_sanitarias'])/f(ed[2026]['part_total'])*100:.1f} %, "
                  f"86-88 = {san/f(ed[2026]['part_total'])*100:.1f} % (dato de referencia: 19 %)")

# --- verificados: Castellón
ter = {(int(r["anio"]), r["territorio"]): r for r in leer("05_territorio_conflictos_2000_2026.csv")}
for y, (h, p, j) in {2012: (17, 391, 521), 2013: (22, 1596, 1434), 2014: (13, 230, 942), 2015: (8, 116, 189),
                     2016: (4, 48, 85), 2017: (13, 268, 819), 2018: (9, 586, 2434), 2019: (11, 204, 1263),
                     2020: (2, 151, 156), 2021: (11, 279, 1845), 2022: (7, 257, 838), 2023: (11, 350, 1058),
                     2024: (11, 2166, 3551), 2025: (8, 153, 279), 2026: (3, 133, 143)}.items():
    x = ter[(y, "Castellón")]
    for k, v in (("huelgas", h), ("participantes", p), ("jornadas", j)):
        igual(f"Castellón conf {y} {k}", f(x[k]), v)
st = {(int(r["anio"]), r["territorio"]): r for r in leer("11_ss_territorio_2019_2026.csv")}
for y, (p, j) in {2022: (346, 560), 2023: (376, 582), 2024: (5243, 6942), 2025: (1736, 2474), 2026: (8780, 41999)}.items():
    igual(f"Castellón SS {y} part", f(st[(y, 'Castellón')]["participantes"]), p)
    igual(f"Castellón SS {y} jorn", f(st[(y, 'Castellón')]["jornadas"]), j)

# --- coherencia interna
larga = {int(r["anio"]): r for r in leer("01_serie_larga_1982_2025.csv")}
for y in range(2000, 2026):
    a, b = c[y], larga[y]
    cerca(f"{y} huelgas monografía vs banco de series", f(a["huelgas"]), f(b["huelgas"]))
    cerca(f"{y} participantes monografía vs banco de series", f(a["participantes"]), f(b["participantes"]))
    cerca(f"{y} jornadas monografía vs banco de series", f(a["jornadas"]), f(b["jornadas"]))
    s = f(a["emp_huelgas"]) + f(a["sec_huelgas"]) + f(a["gen_huelgas"])
    cerca(f"{y} empresa+sector+general = total huelgas", s, f(a["huelgas"]), 0.001)
    s = f(a["priv_huelgas"]) + f(a["pub_huelgas"]) + f(a["mix_huelgas"])
    cerca(f"{y} privado+público+mixto = total", s, f(a["huelgas"]), 0.03)
sec = {int(r["anio"]): r for r in leer("04_sectores_conflictos_2000_2026.csv")}
for y in range(2000, 2027):
    s = sum(f(sec[y][f"{k}_participantes"]) for k in ("agrario", "industria", "construccion", "servicios"))
    cerca(f"{y} suma sectores + generales = total participantes", s + f(c[y]["gen_participantes"]), f(c[y]["participantes"]), 0.001)
for y, r in per.items():
    cerca(f"perfil {y} hombres+mujeres", f(r["part_hombres"]) + f(r["part_mujeres"]), f(r["part_total"]), 0.001)
    cerca(f"perfil {y} edades", sum(f(v) for k, v in r.items() if k.startswith("edad_")), f(r["part_total"]), 0.001)
    cerca(f"perfil {y} nacionalidad", f(r["espanoles"]) + f(r["extranjeros"]), f(r["part_total"]), 0.001)
    cerca(f"perfil {y} contratos", sum(f(v) for k, v in r.items() if k.startswith("contr_")), f(r["part_total"]), 0.001)
for y in range(2019, 2027):
    tot_ss = f(ss[y]["part_total"]) + f([g for g in gen if int(g["anio"]) == y][0]["part_total"]) if y >= 2012 else None
    cerca(f"perfil {y} total = ordinarias + generales", f(per[y]["part_total"]), tot_ss, 0.001)

print("FALLOS:", len(fallos))
for x in fallos:
    print("  ✗", x)
print("AVISOS:", len(avisos))
for x in avisos:
    print("  ·", x)
