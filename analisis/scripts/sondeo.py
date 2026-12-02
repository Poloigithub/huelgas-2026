"""Sondeo de contenido: busca palabras clave en cada hoja de cada fichero.
Uso: python -I scripts/sondeo.py PATRON [solo_fichero_substr]"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from leer import abrir, texto, ruta_anual, DATOS

pat = re.compile(sys.argv[1], re.I)
filt = sys.argv[2] if len(sys.argv) > 2 else ""
files = [ruta_anual(y) for y in range(2000, 2026)] + sorted(glob.glob(os.path.join(DATOS, "mensual", "*.xls")))
for f in files:
    if filt not in f:
        continue
    for h, filas in abrir(f).items():
        for i, r in enumerate(filas):
            s = texto(r)
            if pat.search(s):
                print(os.path.basename(f), h, i, s[:220].replace("\n", " "))
