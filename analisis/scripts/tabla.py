"""Acceso a hojas por etiqueta de fila y por cabecera de columna."""
import os, re, unicodedata, sys
sys.path.insert(0, os.path.dirname(__file__))
from leer import abrir, ruta_anual, DATOS

_cache = {}


def libro(f):
    if isinstance(f, int):
        f = ruta_anual(f)
    elif not os.path.isabs(f):
        for sub in ("mensual", "ss_dic"):
            p = os.path.join(DATOS, sub, f)
            if os.path.exists(p):
                f = p
    if f not in _cache:
        _cache[f] = abrir(f)
    return _cache[f]


def norm(s):
    s = str(s).replace("\n", " ")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\.{2,}", " ", s)        # puntos de relleno
    s = re.sub(r"\(\s*\d+\s*\)|\(\*\)", " ", s)   # llamadas a notas
    s = s.replace(":", " ")
    return re.sub(r"\s+", " ", s).strip()


def esnum(c):
    return isinstance(c, (int, float)) and not isinstance(c, bool)


def num(c):
    if esnum(c):
        return float(c)
    if c is None:
        return 0.0
    t = str(c).strip()
    if t in ("", "-", "null", ".", "..", "--"):
        return 0.0
    try:
        return float(t.replace(".", "").replace(",", "."))
    except ValueError:
        return None


class Hoja:
    def __init__(self, f, hoja):
        wb = libro(f)
        if hoja not in wb:
            # tolera variantes de nombre (I4.2 / I.4.2, espacios)
            alt = {norm(k).replace(".", "").replace(" ", ""): k for k in wb}
            hoja = alt[norm(hoja).replace(".", "").replace(" ", "")]
        self.nombre = hoja
        self.f = f
        self.filas = wb[hoja]
        self._cols()

    def _cols(self):
        """Columna de huelgas, participantes y jornadas según la cabecera.
        Si debajo hay 'Acumulado', se toma la columna acumulada."""
        h = p = j = None
        cab = None
        for i, r in enumerate(self.filas[:16]):
            for k, c in enumerate(r):
                if k == 0 or c in (None, "") or esnum(c):
                    continue
                t = norm(c)
                if h is None and len(t) < 40 and re.match(r"^(huelgas|conflictos)\b", t) and "cierres" not in t:
                    h = k; cab = i
        if cab is not None:
            for i in range(max(0, cab - 2), min(len(self.filas), cab + 4)):
                for k, c in enumerate(self.filas[i]):
                    if k == 0 or c in (None, "") or esnum(c):
                        continue
                    t = norm(c)
                    if len(t) > 60:
                        continue
                    if p is None and "partici" in t:
                        p = k
                    if j is None and t.startswith("jornadas"):
                        j = k
        else:  # hojas solo de afiliados (sin columna de huelgas)
            for i, r in enumerate(self.filas[:16]):
                for k, c in enumerate(r):
                    if k == 0 or c in (None, "") or esnum(c):
                        continue
                    t = norm(c)
                    if len(t) > 60:
                        continue
                    if p is None and t.startswith("partici"):
                        p = k; cab = i
                    if j is None and t.startswith("jornadas"):
                        j = k
        self.c = {"h": h, "p": p, "j": j}
        self.acum = False
        if cab is not None:
            for r in self.filas[cab + 1:cab + 3]:
                if any("acumulado" in norm(c) for c in r if c not in (None, "")):
                    self.acum = True
                    for k in self.c:
                        if self.c[k] is not None:
                            self.c[k] += 1

    def etiqueta(self, r):
        lim = min(v for v in self.c.values() if v is not None) if any(self.c.values()) else len(r)
        return norm(" ".join(str(c) for c in r[:lim] if c not in (None, "") and not esnum(c)))

    def fila(self, patron, desde=0, hasta=None, i0=False):
        rx = re.compile(patron)
        for i, r in enumerate(self.filas[desde:hasta], desde):
            e = self.etiqueta(r)
            if e and rx.search(e) and "_cod" not in e:
                return i if i0 else r
        return None

    def val(self, patron, que="hpj", desde=0, hasta=None):
        r = self.fila(patron, desde, hasta)
        if r is None:
            return None
        out = []
        for q in que:
            k = self.c[q]
            out.append(num(r[k]) if k is not None and k < len(r) else None)
        return out if len(que) > 1 else out[0]

    def ultimo_num(self, patron, desde=0):
        r = self.fila(patron, desde)
        if r is None:
            return None
        nums = [num(c) for c in r[1:] if num(c) is not None and str(c).strip() != ""]
        return nums
