"""Normas que se marcan como hitos en los gráficos, con su referencia en el BOE.
Escribe series/27_hitos_boe.csv y, con --verificar, comprueba en boe.es que cada identificador
corresponde a la norma indicada (así se detectaron dos identificadores erróneos en la primera versión).
Uso (desde analisis/): python3 scripts/hitos_boe.py [--verificar]"""
import csv, os, re, subprocess, sys

HITOS = [
    ("1994-05-19", "Reforma laboral 1994", "Ley 11/1994, de 19 de mayo, por la que se modifican determinados artículos del Estatuto de los Trabajadores", "BOE-A-1994-11610", ""),
    ("2002-05-24", "RDL 5/2002 (desempleo)", "Real Decreto-ley 5/2002, de 24 de mayo, de medidas urgentes para la reforma del sistema de protección por desempleo y mejora de la ocupabilidad", "BOE-A-2002-10097", ""),
    ("2010-09-17", "Reforma laboral 2010", "Ley 35/2010, de 17 de septiembre, de medidas urgentes para la reforma del mercado de trabajo", "BOE-A-2010-14301", ""),
    ("2012-02-10", "Reforma laboral 2012", "Real Decreto-ley 3/2012, de 10 de febrero, de medidas urgentes para la reforma del mercado laboral", "BOE-A-2012-2076",
     "MITES (HUE-SS-E2, nota 1): huelga general del 29 de marzo de 2012 contra la reforma laboral"),
    ("2012-07-13", "RDL 20/2012 (ajuste)", "Real Decreto-ley 20/2012, de 13 de julio, de medidas para garantizar la estabilidad presupuestaria y de fomento de la competitividad", "BOE-A-2012-9364",
     "MITES (HUE-SS-E2, nota 1): huelga general del 14 de noviembre de 2012 contra las políticas de ajuste"),
    ("2020-03-14", "Estado de alarma COVID-19", "Real Decreto 463/2020, de 14 de marzo, por el que se declara el estado de alarma para la gestión de la situación de crisis sanitaria ocasionada por el COVID-19", "BOE-A-2020-3692", ""),
    ("2021-12-28", "Reforma laboral 2021", "Real Decreto-ley 32/2021, de 28 de diciembre, de medidas urgentes para la reforma laboral, la garantía de la estabilidad en el empleo y la transformación del mercado de trabajo", "BOE-A-2021-21788", ""),
]

base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(base, "series", "27_hitos_boe.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["fecha", "etiqueta_corta", "norma", "boe_id", "url", "nota"])
    for f, e, n, i, nota in HITOS:
        w.writerow([f, e, n, i, f"https://www.boe.es/buscar/doc.php?id={i}", nota])
print(len(HITOS), "hitos escritos")

if "--verificar" in sys.argv:
    for f, e, n, i, _ in HITOS:
        html = subprocess.run(["curl", "-sS", "-L", "--max-time", "20", f"https://www.boe.es/buscar/doc.php?id={i}"],
                              capture_output=True, text=True).stdout
        m = re.search(r'<h3 class="documento-tit">([^<]*)', html)
        titulo = m.group(1).strip() if m else ""
        ok = titulo.startswith(n.split(",")[0])
        print("OK " if ok else "NO ", i, "|", titulo[:110])
