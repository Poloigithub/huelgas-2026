"""Inventario: hojas y título de cada hoja en cada fichero. Escribe series/inventario_hojas.csv"""
import csv, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from leer import abrir, titulo, ruta_anual, BASE, DATOS

rows = []
files = [ruta_anual(y) for y in range(2000, 2026)]
files += sorted(glob.glob(os.path.join(DATOS, "mensual", "*.xls")))
for f in files:
    wb = abrir(f)
    for h, filas in wb.items():
        rows.append([os.path.basename(f), h, len(filas), titulo(filas, 6)[:300]])
with open(os.path.join(BASE, "series", "inventario_hojas.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["fichero", "hoja", "filas", "titulo"])
    w.writerows(rows)
print(len(rows), "hojas")
