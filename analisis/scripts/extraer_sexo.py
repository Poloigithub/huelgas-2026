"""Cruces por sexo de los afiliados en huelga (HUE-SS-R1 y R2), 2018-2026.
Fuentes: publicación de diciembre de cada año (hue_SS_12_YY, 2019-2025) y octubre de 2026 (hue_SS_10_26).
2018 se deduce de 2019 menos la variación interanual publicada.
Salida: series/20_ss_cruces_sexo_2018_2026.csv (formato largo)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from tabla import Hoja, norm, num, esnum
from leer import BASE

FUENTES = {y: f"hue_SS_12_{y-2000}.xls" for y in range(2019, 2026)}
FUENTES[2026] = "hue_SS_10_26.xls"
filas, avisos = [], []


def leer_hoja(f, h):
    t = Hoja(f, h)
    grupo, out = "", []
    for r in t.filas:
        txt = [str(c).strip() for c in r if c not in (None, "") and not esnum(c)]
        v = [num(c) for c in r if esnum(c)]
        if not txt:
            continue
        if len(v) < 12:
            if txt[0].isupper() and len(txt[0]) < 60:
                grupo = txt[0]
            continue
        # participantes: total, hombres, mujeres | variación (3) | jornadas: total, hombres, mujeres | variación (3)
        out.append((grupo if norm(txt[0]) != "total" else "TOTAL", txt[0], v))
    return out


for y, f in FUENTES.items():
    for h in ("HUE-SS-R1", "HUE-SS-R2"):
        for grupo, cat, v in leer_hoja(f, h):
            if h == "HUE-SS-R2" and grupo == "TOTAL":
                continue
            filas.append([y, h, grupo, cat, "participantes", v[0], v[1], v[2], f])
            filas.append([y, h, grupo, cat, "jornadas", v[6], v[7], v[8], f])
            if y == 2019:   # 2018 = 2019 - variación
                filas.append([2018, h, grupo, cat, "participantes", v[0] - v[3], v[1] - v[4], v[2] - v[5], f + " (deducido)"])
                filas.append([2018, h, grupo, cat, "jornadas", v[6] - v[9], v[7] - v[10], v[8] - v[11], f + " (deducido)"])

# controles: hombres + mujeres = total; suma de edades = total
import collections
idx = collections.defaultdict(dict)
for r in filas:
    idx[(r[0], r[4])][(r[1], r[2], r[3])] = r
    if abs(r[6] + r[7] - r[5]) > 1:
        avisos.append(f"{r[0]} {r[3]} {r[4]}: H+M={r[6]+r[7]:,.0f} ≠ total {r[5]:,.0f}")
for (y, var), d in idx.items():
    tot = [r for k, r in d.items() if k[1] == "TOTAL"][0][5]
    ed = sum(r[5] for k, r in d.items() if k[1] == "EDAD")
    if abs(ed - tot) > 1:
        avisos.append(f"{y} {var}: suma edades {ed:,.0f} ≠ total {tot:,.0f}")

with open(os.path.join(BASE, "series", "20_ss_cruces_sexo_2018_2026.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["anio", "hoja", "grupo", "categoria", "variable", "total", "hombres", "mujeres", "fichero"])
    w.writerows(sorted(filas, key=lambda r: (r[0], r[1])))
print(len(filas), "filas")
print("AVISOS:", len(avisos), *avisos[:20], sep="\n  ")
