"""Acumulado mes a mes de 2026 (afiliados a la Seguridad Social en huelga) para las tres provincias valencianas.
Fuente: HUE-SS-4 de cada publicación mensual de 2026 (hue_SS_01_26.xls ... hue_SS_10_26.xls), columnas de
acumulado del año (participantes y jornadas). Cada fichero da el acumulado hasta ese mes tal como se publicó
(los meses anteriores pueden revisarse en publicaciones posteriores).
Salida: series/35_ss_cv_acumulado_mensual_2026.csv"""
import os, sys, csv
sys.path.insert(0, os.path.dirname(__file__))
from tabla import Hoja
import extraer as E

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
PROVS = ["Castellón", "Valencia", "Alicante"]
filas = []
for m in range(1, 13):
    f = f"hue_SS_{m:02d}_26.xls"
    try:
        t = Hoja(f, "HUE-SS-4")
    except Exception:
        continue
    for nom in PROVS:
        p = [p for n, p in E.PROV if n == nom][0]
        i = t.fila(p, i0=True)
        v = E.nums(t.filas[i])
        filas.append([m, MESES[m - 1], nom, v[1], v[3]])   # acumulado: participantes, jornadas
out = os.path.join(E.BASE if hasattr(E, "BASE") else os.path.dirname(os.path.dirname(__file__)), "series", "35_ss_cv_acumulado_mensual_2026.csv")
with open(out, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["mes_num", "mes", "provincia", "participantes_acum", "jornadas_acum"]); w.writerows(filas)
print(out, len(filas))
