"""Serie larga por sector y rama (CNAE-93), conflictos desarrollados, 1986-2008.
Fuente: banco de series MITES, fichero 32.xls («Series CNAE-93»), hojas acumuladas '3 sectores'/'3 ramas' (participantes)
y '4 sectores'/'4 ramas' (jornadas): se toma el acumulado de diciembre.
Salida: series/26_conf_sectores_cnae93_1986_2008.csv"""
import os, sys
import xlrd
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from leer import BASE

wb = xlrd.open_workbook(os.path.join(BASE, "datos", "series_largas", "32_CNAE93.xls"))
SECT = ["total", "agrario", "industria", "construccion", "servicios", "generales"]
# columnas de ramas (índice en la hoja), agrupadas de forma equivalente a los grupos CNAE-2009 del informe
RAMAS = {"educacion": [40], "sanidad": [41], "administracion": [39], "metal": list(range(16, 24)), "transporte": [31, 32, 33, 34]}


def diciembre(hoja, cols):
    s = wb.sheet_by_name(hoja)
    # el año se deduce contando los eneros: en '3 ramas' la fila de diciembre de 2005 está etiquetada como 2006
    out, y = {}, 1985
    for i in range(8, s.nrows):
        r = s.row_values(i)
        mes = str(r[1]).strip()
        if mes == "Enero":
            y += 1
        if mes == "Diciembre":
            out[y] = cols(r)
    return out


filas = {}
for var, hs, hr in (("participantes", "3 sectores", "3 ramas"), ("jornadas", "4 sectores", "4 ramas")):
    sec = diciembre(hs, lambda r: [float(x or 0) for x in r[2:8]])
    ram = diciembre(hr, lambda r: {k: sum(float(r[c] or 0) for c in cs) for k, cs in RAMAS.items()})
    for y in sec:
        f = filas.setdefault(y, {"anio": y})
        for k, v in zip(SECT, sec[y]):
            f[f"{var}_{k}"] = v
        for k, v in ram[y].items():
            f[f"{var}_{k}"] = v
df = pd.DataFrame(sorted(filas.values(), key=lambda f: f["anio"]))
# control: sectores + generales = total
for var in ("participantes", "jornadas"):
    dif = df[[f"{var}_{k}" for k in SECT[1:]]].sum(axis=1) - df[f"{var}_total"]
    if dif.abs().max() > 1:
        print("AVISO", var, "sectores+generales ≠ total en", df.anio[dif.abs() > 1].tolist())
df.to_csv(os.path.join(BASE, "series", "26_conf_sectores_cnae93_1986_2008.csv"), index=False, float_format="%.0f")

# contraste con las monografías 2000-2008
mono = pd.read_csv(os.path.join(BASE, "series", "04_sectores_conflictos_2000_2026.csv")).set_index("anio")
d = df.set_index("anio")
print("Contraste 2000-2008 (participantes): CNAE-93 banco / monografía")
for y in range(2000, 2009):
    print(y, *[f"{k}: {d.loc[y, 'participantes_'+k]:,.0f}/{mono.loc[y, k+'_participantes']:,.0f}"
               for k in ("industria", "servicios", "educacion", "sanidad")])
print(df[["anio", "participantes_total", "participantes_generales", "jornadas_total"]].to_string(index=False))
