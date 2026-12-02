"""Muestra una hoja: python -I scripts/ver.py FICHERO HOJA [desde] [hasta]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from leer import abrir, ruta_anual, DATOS
f = sys.argv[1]
if f.isdigit(): f = ruta_anual(int(f))
elif not os.path.exists(f): f = os.path.join(DATOS, "mensual", f)
h = sys.argv[2]; a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else 200
for i, r in enumerate(abrir(f)[h][a:b]):
    s = ' ; '.join((('%g' % c) if isinstance(c, float) else str(c).strip().replace('\n',' ')) for c in r if c not in (None, ''))
    if s: print(a + i, s[:260])
