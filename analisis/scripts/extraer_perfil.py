"""Amplía el perfil de quien hace huelga:
 15  participantes por división de actividad (Seguridad Social, 2019-2026)
 16  participantes y huelgas por división de actividad (conflictos, 2009-2026; CNAE-2009/2025)
 17  perfil 2018 deducido (2019 menos la variación interanual publicada en HUE-SS-R1/R2 de dic-2019)
 18  grupos de actividad («en qué trabaja quien hace huelga») a partir de 15 y 16
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from tabla import Hoja, norm, num, esnum
from leer import BASE

OUT = os.path.join(BASE, "series")
S26, M26 = "hue_SS_10_26.xls", "hue_08_26.xls"

GRUPOS = [  # (grupo, divisiones CNAE-2009 / CNAE 2025)
    ("Educación", [85]),
    ("Sanidad", [86]),
    ("Residencias y servicios sociales", [87, 88]),
    ("Administración pública", [84]),
    ("Transporte, logística y correos", list(range(49, 54))),
    ("Metal y vehículos", list(range(24, 31)) + [33]),
    ("Otra industria y energía", list(range(5, 24)) + [31, 32] + list(range(35, 40))),
    ("Construcción", [41, 42, 43]),
    ("Comercio", [45, 46, 47]),
    ("Hostelería", [55, 56]),
    ("Información, telecom. y medios", list(range(58, 64))),
    ("Finanzas y seguros", [64, 65, 66]),
    ("Limpieza, seguridad y serv. a empresas", list(range(77, 83))),
    ("Actividades profesionales e inmobiliarias", list(range(68, 76))),
    ("Cultura, deporte y otros servicios", list(range(90, 100))),
    ("Agrario", [1, 2, 3]),
]
GRUPO_DE = {dv: g for g, ds in GRUPOS for dv in ds}


def nums(r):
    return [num(c) for c in r if esnum(c) or str(c).strip() == "-"]


def divisiones_ss(y):
    if y <= 2021:
        t, pick = Hoja(f"hue_SS_12_{y-2000}.xls", "HUE-SS-3-I"), -1
    elif y <= 2025:
        t, pick = Hoja(y, "HUE-SS-II"), 0
    else:
        t, pick = Hoja(S26, "HUE-SS-3"), 1
    tot, out, en_div = None, {}, False
    for r in t.filas:
        txt = [str(c).strip() for c in r if c not in (None, "") and not esnum(c)]
        if not txt:
            continue
        e = norm(" ".join(txt))
        v = nums(r)
        if e.startswith("total") and tot is None and v:
            tot = v[pick]
        if e.startswith("divisiones"):
            en_div = True; continue
        m = re.match(r"^(\d{2})\b", e)
        if en_div and m and v:
            out[int(m.group(1))] = (" ".join(txt), v[pick])
    return tot, out


def divisiones_conf(y):
    t = Hoja(M26, "HUE-4") if y == 2026 else Hoja(y, "I.4.2" if y < 2014 else "HUE-II.1")
    out, en_div = {}, False
    tot = t.val(r"^(t ?o ?t ?a ?l|totales?)$")
    gen = t.val(r"^huelgas? generale?s?$") or [0, 0, 0]
    for r in t.filas:
        e = t.etiqueta(r)
        if e.startswith("divisiones"):
            en_div = True; continue
        m = re.match(r"^(\d{2})\b", e)
        if m and (en_div or y < 2014):
            vals = [num(r[t.c[k]]) for k in "hpj"]
            if None not in vals:
                out[int(m.group(1))] = (e, vals)
    return tot, gen, out


def guardar(nombre, cab, filas):
    with open(os.path.join(OUT, nombre), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(cab); w.writerows(filas)
    print(nombre, len(filas), "filas")


avisos = []
# ---- 15 SS por división
f15, g18 = [], []
for y in range(2019, 2027):
    tot, dv = divisiones_ss(y)
    s = sum(v for _, v in dv.values())
    if abs(s - tot) > 1:
        avisos.append(f"SS {y}: suma de divisiones {s:,.0f} ≠ total {tot:,.0f}")
    sin = [k for k in dv if k not in GRUPO_DE]
    if sin:
        avisos.append(f"SS {y}: divisiones sin grupo {sin}")
    for k, (lab, v) in sorted(dv.items()):
        f15.append([y, k, lab, v, GRUPO_DE.get(k, "Otros")])
    agg = {}
    for k, (lab, v) in dv.items():
        agg[GRUPO_DE.get(k, "Otros")] = agg.get(GRUPO_DE.get(k, "Otros"), 0) + v
    for g, v in agg.items():
        g18.append(["Seguridad Social", y, g, v, tot, v / tot * 100])
guardar("15_ss_participantes_division_2019_2026.csv", ["anio", "division", "etiqueta", "participantes", "grupo"], f15)

# ---- 16 conflictos por división (2009-2026)
f16 = []
for y in range(2009, 2027):
    tot, gen, dv = divisiones_conf(y)
    po = tot[1] - gen[1]
    s = sum(v[1] for _, v in dv.values())
    if abs(s - po) > 1:
        avisos.append(f"Conflictos {y}: suma de divisiones {s:,.0f} ≠ participantes ordinarios {po:,.0f}")
    agg = {}
    for k, (lab, v) in sorted(dv.items()):
        f16.append([y, k, lab] + v + [GRUPO_DE.get(k, "Otros")])
        g = GRUPO_DE.get(k, "Otros")
        a = agg.setdefault(g, [0, 0])
        a[0] += v[0]; a[1] += v[1]
    for g, (h, p) in agg.items():
        g18.append(["Conflictos", y, g, p, s, p / s * 100 if s else None])   # denominador: suma de divisiones
guardar("16_conf_division_2009_2026.csv", ["anio", "division", "etiqueta", "huelgas", "participantes", "jornadas", "grupo"], f16)
guardar("18_grupos_actividad.csv", ["fuente", "anio", "grupo", "participantes", "total", "pct"], g18)

# ---- 17 perfil 2018 deducido
t1 = Hoja("hue_SS_12_19.xls", "HUE-SS-R1"); t2 = Hoja("hue_SS_12_19.xls", "HUE-SS-R2")
f17 = []
for t in (t1, t2):
    for r in t.filas:
        txt = [str(c).strip() for c in r if c not in (None, "") and not esnum(c)]
        v = nums(r)
        if txt and len(v) >= 12:
            # participantes: total, hombres, mujeres ; variación total, hombres, mujeres
            f17.append([t.nombre, txt[0], v[0] - v[3], v[1] - v[4], v[2] - v[5], v[0], v[3]])
guardar("17_ss_perfil_2018_deducido.csv",
        ["hoja", "categoria", "part_2018_total", "part_2018_hombres", "part_2018_mujeres", "part_2019_total", "variacion"], f17)
print("\nAVISOS:", *avisos, sep="\n  ")
