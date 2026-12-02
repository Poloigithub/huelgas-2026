"""Utilidades comunes para leer los .xls/.xlsx de MITES como listas de filas."""
import os
import xlrd
import openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(BASE, "datos")


def ruta_anual(y):
    ext = "xlsx" if y <= 2011 else "xls"
    return os.path.join(DATOS, "anual", f"hue_monografica_{y}.{ext}")


def abrir(path):
    """Devuelve dict {hoja: [[celdas]]} con valores como str/float."""
    out = {}
    if path.endswith(".xlsx"):
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for ws in wb.worksheets:
            out[ws.title] = [list(r) for r in ws.iter_rows(values_only=True)]
    else:
        wb = xlrd.open_workbook(path)
        for sh in wb.sheets():
            out[sh.name] = [sh.row_values(i) for i in range(sh.nrows)]
    return out


def texto(fila):
    return " ".join(str(c).strip() for c in fila if c not in (None, "")).strip()


def titulo(filas, n=8):
    """Primeras líneas con texto de la hoja (título del cuadro)."""
    t = []
    for f in filas[:n]:
        s = texto(f)
        if s:
            t.append(s)
    return " | ".join(t)
