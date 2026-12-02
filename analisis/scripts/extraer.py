"""Extrae todas las series a ./series/*.csv
Uso: .venv/bin/python -I scripts/extraer.py"""
import csv, html, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from tabla import Hoja, norm, num, esnum
from leer import BASE, DATOS

OUT = os.path.join(BASE, "series")
M26 = "hue_08_26.xls"        # último mensual de conflictos (ene-ago 2026)
S26 = "hue_SS_10_26.xls"     # último mensual de afiliados (ene-oct 2026)
TOT = r"^(t ?o ?t ?a ?l|totales?)$"
ANOS = list(range(2000, 2026))
avisos = []


def guardar(nombre, filas, cab):
    with open(os.path.join(OUT, nombre), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cab)
        for r in filas:
            w.writerow([("" if v is None else (round(v, 4) if isinstance(v, float) else v)) for v in r])
    print(f"{nombre}: {len(filas)} filas")


def ok(v, que, n=3):
    if v is None or (isinstance(v, list) and any(x is None for x in v)):
        avisos.append(que)
    return v if v is not None else [None] * n


def nums(r):
    return [num(c) for c in r[1:] if (esnum(c) or str(c).strip() in ("-",)) and num(c) is not None]


# ---------------------------------------------------------------- 1. serie larga
def serie_larga():
    datos = {}
    for v, nom in (("18", "huelgas"), ("19", "participantes"), ("20", "jornadas")):
        t = open(os.path.join(DATOS, "series_largas", f"serie_{v}.htm"), encoding="latin1").read()
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I):
            cel = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                   for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)]
            cel = [c for c in cel if c]
            if len(cel) >= 3 and re.fullmatch(r"\d{4}", cel[0]) and cel[1] == "Diciembre":
                vals = [int(c.replace(".", "")) for c in cel[2:]]
                y = int(cel[0])
                # columnas: mes(Total[,Empresa,Sector],Generales) + acumulado(ídem)
                n = len(vals) // 2
                acum = vals[n:]
                d = datos.setdefault(y, {})
                d[nom] = acum[0]
                d[nom + "_generales"] = acum[-1] if n > 1 else 0
    filas = [[y, d["huelgas"], d["huelgas_generales"], d["participantes"], d["participantes_generales"],
              d["jornadas"], d["jornadas_generales"]] for y, d in sorted(datos.items())]
    guardar("01_serie_larga_1982_2025.csv", filas,
            ["anio", "huelgas", "huelgas_generales", "participantes", "participantes_generales",
             "jornadas", "jornadas_generales"])
    return {r[0]: r for r in filas}


# ---------------------------------------------------------------- 2. conflictos anual
def hoja(y, vieja, nueva):
    return Hoja(y, vieja if y < 2014 else nueva)


def conflictos(larga):
    filas = []
    for y in ANOS + [2026]:
        r = {"anio": y}
        if y == 2026:
            t = Hoja(M26, "HUE-R1")
        else:
            t = hoja(y, "I.2", "HUE-I.1")
        r["huelgas"], r["participantes"], r["jornadas"] = ok(t.val(TOT), f"{y} total")
        # huelgas generales incluidas en conflictos (fila de la tabla sectorial)
        if y < 2014:
            g = Hoja(y, "I.4.2").val(r"^huelgas? generale?s?$")
            r["gen_huelgas"], r["gen_participantes"], r["gen_jornadas"] = g if g else [0, 0, 0]
        else:
            r["gen_huelgas"] = r["gen_participantes"] = r["gen_jornadas"] = 0
        # ámbito sectorial
        if y < 2014:
            e = [t.val(p) for p in (r"^centro/?s de una empresa|^uno o varios centros",
                                    r"^todos los centros", r"^conjunto (de )?empresas")]
            if e[0] is None:   # 2009: la fila "Centro/s de una empresa" no tiene etiqueta
                i0 = t.fila(r"^ambito sectorial", i0=True)
                rr = t.filas[i0 + 1]
                e[0] = [num(rr[t.c[k]]) for k in "hpj"]
                avisos.append(f"{y} ambito: fila 'centros de una empresa' sin etiqueta, tomada la siguiente a 'ambito sectorial'")
            e = [sum(x[i] or 0 for x in e if x) for i in range(3)]
            s = t.val(r"^sector$")
        else:
            e = t.val(r"^empresa$")
            s = t.val(r"^sector$")
        r["emp_huelgas"], r["emp_participantes"], r["emp_jornadas"] = ok(e, f"{y} empresa")
        r["sec_huelgas"], r["sec_participantes"], r["sec_jornadas"] = ok(s, f"{y} sector")
        # ámbito institucional
        r["priv_huelgas"], r["priv_participantes"], r["priv_jornadas"] = ok(t.val(r"^sector privado$"), f"{y} privado")
        r["pub_huelgas"], r["pub_participantes"], r["pub_jornadas"] = ok(t.val(r"^sector publico$"), f"{y} publico")
        r["mix_huelgas"], r["mix_participantes"], r["mix_jornadas"] = ok(t.val(r"^sector privado y publico"), f"{y} mixto")
        # motivación
        tm = Hoja(M26, "HUE-R1") if y == 2026 else hoja(y, "I.6", "HUE-I.2")
        r["negc_huelgas"], r["negc_participantes"], r["negc_jornadas"] = ok(
            tm.val(r"^(conflictos? )?derivados del proceso de neg"), f"{y} neg. colectiva")
        r["nolab_huelgas"], r["nolab_participantes"], r["nolab_jornadas"] = ok(
            tm.val(r"^motivos no estrictamente laborales"), f"{y} no laborales")
        if y < 2026:
            r["polec_huelgas"], r["polec_participantes"], r["polec_jornadas"] = ok(
                tm.val(r"politica economico"), f"{y} politica economica")
        # convenio de sector
        if y < 2026:
            tc = hoja(y, "I.3", "HUE-I.2")
            r["convsec_huelgas"], r["convsec_participantes"], r["convsec_jornadas"] = ok(
                tc.val(r"^convenio de sector|^sector$|^convenios? sectorial"), f"{y} convenio sector")
        # duración y resultado (no hay en 2026)
        if y < 2026:
            td = hoja(y, "I.8", "HUE-I.4")
            i0 = td.fila(r"^dias de duracion", i0=True)
            for k, p in (("d1", r"^1 dia"), ("d2_5", r"^de 2 a 5"), ("d6_10", r"^de 6 a 10"),
                         ("d11_20", r"^de 11 a 20"), ("d21_30", r"^de 21 a 30"), ("d30", r"^mas de 30"),
                         ("dnt", r"^no terminad")):
                v = td.val(p, "hj", desde=i0 or 0)
                if v is None and k == "d1" and i0 is not None:   # 2009: etiqueta "1 dia" vacia
                    rr = td.filas[i0 + 1]; v = [num(rr[td.c["h"]]), num(rr[td.c["j"]])]
                    avisos.append(f"{y} duracion 1 dia: fila sin etiqueta, tomada la siguiente a 'dias de duracion'")
                r[k + "_huelgas"], r[k + "_jornadas"] = ok(v, f"{y} duracion {k}", 2)
            tr = hoja(y, "I.13", "HUE-I.6")
            r["term_huelgas"], r["term_participantes"], r["term_jornadas"] = ok(tr.val(TOT), f"{y} terminadas")
            r["acu_huelgas"], r["acu_participantes"], r["acu_jornadas"] = ok(tr.val(r"^con acuerdo$"), f"{y} acuerdo")
        filas.append(r)
    cab = list(filas[0].keys())
    for f in filas:
        for k in f:
            if k not in cab:
                cab.append(k)
    guardar("02_conflictos_anual_2000_2026.csv", [[f.get(k) for k in cab] for f in filas], cab)
    return filas


# ---------------------------------------------------------------- 3. convocantes
ORGS = [("comites", r"^delegados o comite"), ("grupo_trabajadores", r"^grupo de trabajadores"),
        ("UGT", r"^u ?\.?g ?\.?t"), ("CCOO", r"^cc ?\.?oo"), ("ELA", r"^ela"), ("CIG", r"^cig$"),
        ("INTG", r"^intg"), ("USO", r"^u ?\.?s ?\.?o"), ("CGT", r"^cgt"), ("CNT", r"^c ?\.?n ?\.?t"),
        ("otros_sindicatos", r"^otros +sindicatos"), ("otros_convocantes", r"^otros convocantes"),
        ("no_consta", r"^no consta")]


def convocantes():
    filas = []
    for y in ANOS:
        t = hoja(y, "I.7", "HUE-I.3")
        for org, p in ORGS:
            v = t.val(p)
            if v is None:
                continue
            filas.append([y, org] + v)
    guardar("03_convocantes_2000_2025.csv", filas, ["anio", "convocante", "pct_huelgas", "pct_participantes", "pct_jornadas"])


# ---------------------------------------------------------------- 4. sectores (conflictos)
def sectores():
    filas = []
    for y in ANOS + [2026]:
        t = Hoja(M26, "HUE-4") if y == 2026 else hoja(y, "I.4.2", "HUE-II.1")
        r = [y]
        for p in (r"^agrario$", r"^industria$", r"^construccion$", r"^servicios$"):
            r += ok(t.val(p), f"{y} sector {p}")
        if y <= 2008:  # CNAE-93: ramas
            ed = t.val(r"^educacion")
            sa = t.val(r"^act(iv)?\.? ?sanitarias")
        else:
            ed = t.val(r"^85 ?-? ?educacion")
            # sanidad y servicios sociales = divisiones 86 + 87 + 88 (equivale a la rama CNAE-93)
            parts = [t.val(r"^86 ?-? ?actividades sanitarias"), t.val(r"^87 ?-? ?asistencia"), t.val(r"^88 ?-? ?actividades de servicios sociales")]
            sa = None if any(x is None for x in parts) else [sum(x[i] for x in parts) for i in range(3)]
        r += ok(ed, f"{y} educacion") + ok(sa, f"{y} sanidad")
        filas.append(r)
    cab = ["anio"] + [f"{s}_{m}" for s in ("agrario", "industria", "construccion", "servicios", "educacion", "sanidad")
                      for m in ("huelgas", "participantes", "jornadas")]
    guardar("04_sectores_conflictos_2000_2026.csv", filas, cab)


# ---------------------------------------------------------------- 5. territorio (conflictos)
CCAA = [("Andalucía", r"^andaluc"), ("Aragón", r"^aragon"), ("Asturias", r"^asturias"),
        ("Baleares", r"^(balears|baleares|illes balears)"), ("Canarias", r"^canarias"), ("Cantabria", r"^cantabria"),
        ("Castilla-La Mancha", r"^castilla ?-? ?la mancha"), ("Castilla y León", r"^castilla y leon"),
        ("Cataluña", r"^catalu"), ("C. Valenciana", r"^(comunidad|comunitat) valenciana"),
        ("Extremadura", r"^extremadura"), ("Galicia", r"^galicia"), ("Madrid", r"^madrid"),
        ("Murcia", r"^murcia"), ("Navarra", r"^navarra"), ("País Vasco", r"^pais vasco"),
        ("La Rioja", r"^(la )?rioja"), ("Ceuta", r"^ceuta"), ("Melilla", r"^melilla")]
PROV = [("Castellón", r"^castell"), ("Valencia", r"^valencia"), ("Alicante", r"^alicant"),
        ("Álava", r"^(alava|araba)"), ("Gipuzkoa", r"^(gipuzkoa|guipuzcoa)"), ("Bizkaia", r"^(bizkaia|vizcaya)"),
        ("Navarra (prov.)", r"^navarra")]


def buscar_terr(hojas, p, tras=None):
    """Busca en una o varias hojas (II.1 + cont1). Si 'tras', busca la segunda aparición
    (provincia homónima de una comunidad uniprovincial)."""
    for t in hojas:
        i = t.fila(p, i0=True)
        if i is not None:
            if tras:
                j = t.fila(p, desde=i + 1, i0=True)
                i = j if j is not None else i
            return t.val(p, desde=i)
    return None


def territorio():
    filas = []
    for y in ANOS + [2026]:
        if y == 2026:
            hs = [Hoja(M26, "HUE-3")]
        elif y < 2014:
            hs = [Hoja(y, "II.1")]
            wbn = [k for k in __import__("tabla").libro(y) if norm(k) in ("cont1",)]
            hs += [Hoja(y, k) for k in wbn]
        else:
            hs = [Hoja(y, "HUE-III.1")]
        for nom, p in CCAA:
            v = buscar_terr(hs, p)
            if v is None and nom in ("Ceuta", "Melilla"):
                continue
            filas.append([y, "ccaa", nom] + ok(v, f"{y} {nom}"))
        for nom, p in PROV:
            v = buscar_terr(hs, p, tras=nom == "Navarra (prov.)")
            filas.append([y, "provincia", nom] + ok(v, f"{y} {nom}"))
    guardar("05_territorio_conflictos_2000_2026.csv", filas, ["anio", "nivel", "territorio", "huelgas", "participantes", "jornadas"])


# ---------------------------------------------------------------- 6. afiliados en huelga (SS)
def lab(r):
    for c in r:
        if c not in (None, "") and not esnum(c):
            return norm(c), str(c).strip()
    return "", ""


def bloque_anual(t, n):
    """Filas de evolucion anual: devuelve {anio: valores} usando la primera aparicion de cada anio
    (la segunda es el mismo periodo del ano anterior). Las filas 'AAAA:' vacias toman la siguiente
    '(Enero-...)'. Para en la segunda cabecera 'AÑOS'."""
    res, pend, cab = {}, None, 0
    conv = []
    for r in t.filas:
        e, raw = lab(r)
        if e.startswith("anos"):
            cab += 1
            if cab > 1:
                break
        v = nums(r)
        m = re.match(r"^(20\d\d)", e)
        if m:
            y = int(m.group(1))
            if len(v) >= n:
                if y not in res:
                    res[y] = v[:n]
                pend = None
            else:
                pend = y
            cur = y
            continue
        if pend and e.startswith("(enero") and len(v) >= n:
            if pend not in res:
                res[pend] = v[:n]
            pend = None
            continue
        if e.startswith("conv") and len(v) >= n:
            conv.append([cur, raw] + v[:n])
    return res, conv


def ss_evolucion():
    res, _ = bloque_anual(Hoja(S26, "HUE-SS-E1"), 8)
    guardar("06_ss_ordinarias_contrato_2012_2026.csv", [[y] + v for y, v in sorted(res.items())],
            ["anio", "part_total", "part_indefinido", "part_fijo_disc", "part_temporal",
             "jorn_total", "jorn_indefinido", "jorn_fijo_disc", "jorn_temporal"])
    res, conv = bloque_anual(Hoja(S26, "HUE-SS-E3"), 10)
    # quitar convocatorias duplicadas (bloque 2025 ene-oct)
    vistos, cv = set(), []
    for c in conv:
        k = (c[0], c[1])
        if k not in vistos:
            vistos.add(k); cv.append(c)
    filas = [[y, "TOTAL"] + v for y, v in sorted(res.items())] + cv
    filas.sort(key=lambda f: (f[0], f[1] != "TOTAL"))
    guardar("07_ss_huelgas_generales_2012_2026.csv", filas,
            ["anio", "convocatoria"] + [f"{a}_{s}" for a in ("part", "jorn") for s in ("total", "agrario", "industria", "construccion", "servicios")])
    res, _ = bloque_anual(Hoja(S26, "HUE-SS-E2"), 10)
    guardar("08_ss_ordinarias_sector_2012_2026.csv", [[y] + v for y, v in sorted(res.items())],
            ["anio"] + [f"{a}_{s}" for a in ("part", "jorn") for s in ("total", "agrario", "industria", "construccion", "servicios")])


EDADES = ["16 a 19", "20 a 24", "25 a 29", "30 a 34", "35 a 39", "40 a 44", "45 a 49", "50 a 54", "55 a 59", "60 a 64", "65 y mas"]
CONTR = [("indef_completa", r"^indefinido tiempo completo"), ("indef_parcial", r"^indefinido tiempo parcial"),
         ("fijo_discontinuo", r"^fijos? discontinuos"), ("temp_completa", r"^temporal tiempo completo"),
         ("temp_parcial", r"^temporal tiempo parcial"), ("otros", r"^otros")]


def ss_perfil():
    filas = []
    fuentes = {2019: ("hue_SS_12_19.xls", "dic"), 2020: ("hue_SS_12_20.xls", "dic"), 2021: ("hue_SS_12_21.xls", "dic"),
               2022: (2022, "mono"), 2023: (2023, "mono"), 2024: (2024, "mono"), 2025: (2025, "mono"), 2026: (S26, "dic")}
    for y, (f, tipo) in fuentes.items():
        r = {"anio": y}
        if tipo == "dic":
            t = Hoja(f, "HUE-SS-R1"); t2 = Hoja(f, "HUE-SS-R2")
            g = lambda tt, p: (lambda row: [num(row[1]), num(row[2]), num(row[3])] if row else None)(
                [None] + nums(tt.fila(p)) if tt.fila(p) else None)
            # columnas: Total, Hombres, Mujeres (participantes)
            def tri(tt, p):
                row = tt.fila(p)
                if row is None:
                    return [None] * 3
                v = nums(row); return v[:3]
            r["part_total"], r["part_hombres"], r["part_mujeres"] = tri(t, TOT)
            for e in EDADES:
                r["edad_" + e.replace(" ", "_")] = tri(t, "de " + e)[0]
            r["espanoles"] = tri(t, r"^espanol")[0]
            r["extranjeros"] = tri(t, r"^extranjer")[0]
            for k, p in CONTR:
                r["contr_" + k] = tri(t2, p)[0]
        else:
            t = Hoja(f, "HUE-SS-I")
            one = lambda p: (nums(t.fila(p)) or [None])[0] if t.fila(p) else None
            r["part_total"] = one(TOT); r["part_hombres"] = one(r"^hombres?$"); r["part_mujeres"] = one(r"^mujer(es)?$")
            for e in EDADES:
                r["edad_" + e.replace(" ", "_")] = one("de " + e)
            r["espanoles"] = one(r"^espanol"); r["extranjeros"] = one(r"^extranjer")
            for k, p in CONTR:
                r["contr_" + k] = one(p)
        for k, v in r.items():
            if v is None:
                avisos.append(f"perfil {y} {k}")
        filas.append(r)
    cab = list(filas[0].keys())
    guardar("09_ss_perfil_2019_2026.csv", [[f[k] for k in cab] for f in filas], cab)


def ss_sector_division():
    """Educación (85) y sanidad (86) entre participantes SS (incluye huelgas generales)."""
    filas = []
    for y in range(2019, 2027):
        if y <= 2021:
            t = Hoja(f"hue_SS_12_{y-2000}.xls", "HUE-SS-3-I")
            last = lambda p: nums(t.fila(p))[-1] if t.fila(p) else None
            tot, ed, sa = last(TOT), last(r"^85 educacion"), last(r"^86 actividades sanitarias")
            res = last(r"^87 "); soc = last(r"^88 ")
        elif y <= 2025:
            t = Hoja(y, "HUE-SS-II")
            f0 = lambda p: nums(t.fila(p))[0] if t.fila(p) else None
            tot, ed, sa, res, soc = f0(TOT), f0(r"^85 educacion"), f0(r"^86 actividades sanitarias"), f0(r"^87 "), f0(r"^88 ")
        else:
            t = Hoja(S26, "HUE-SS-3")
            f1 = lambda p: nums(t.fila(p))[1] if t.fila(p) else None
            tot, ed, sa, res, soc = f1(TOT), f1(r"^85 ?-? ?educacion"), f1(r"^86 ?-? ?actividades sanitarias"), f1(r"^87 "), f1(r"^88 ")
        filas.append([y, tot, ed, sa, res, soc])
        if None in filas[-1]:
            avisos.append(f"ss division {y}: {filas[-1]}")
    guardar("10_ss_educacion_sanidad_2019_2026.csv", filas,
            ["anio", "part_total", "part_85_educacion", "part_86_sanitarias", "part_87_residencias", "part_88_serv_sociales"])


def ss_territorio():
    filas = []
    for y in range(2019, 2027):
        if y <= 2021:
            t = Hoja(f"hue_SS_12_{y-2000}.xls", "HUE-SS-R3"); col = (0, 4)   # total part, total jorn (la 3 es la variación)
        elif y <= 2025:
            t = Hoja(y, "HUE-SS-III"); col = (0, 1)
        else:
            t = Hoja(S26, "HUE-SS-4"); col = (1, 3)   # acumulado ene-oct
        for nivel, lista in (("ccaa", CCAA), ("provincia", PROV)):
            for nom, p in lista:
                if nivel == "provincia" and y <= 2021:
                    continue
                i = t.fila(p, i0=True)
                if i is not None and nom == "Navarra (prov.)":
                    j = t.fila(p, desde=i + 1, i0=True); i = j if j is not None else i
                if i is None:
                    if nom not in ("Ceuta", "Melilla"):
                        avisos.append(f"ss terr {y} {nom}")
                    continue
                v = nums(t.filas[i])
                filas.append([y, nivel, nom, v[col[0]], v[col[1]]])
    guardar("11_ss_territorio_2019_2026.csv", filas, ["anio", "nivel", "territorio", "participantes", "jornadas"])


def ss_tasas_2026():
    """HUE-SS-5: acumulado ene-oct 2026 -> participantes, jornadas, tasa por 1.000 afiliados,
    afiliados implícitos (= jornadas / tasa x 1.000) y peso entre afiliados."""
    t = Hoja(S26, "HUE-SS-5")
    filas, grupo = [], ""
    tot_af = None
    for r in t.filas[8:]:
        _, e = lab(r)
        if not e:
            continue
        v = nums(r)
        if len(v) < 6:
            if e.isupper():
                grupo = e
            continue
        part, jorn, tasa = v[3], v[4], v[5]
        af = jorn / tasa * 1000 if tasa else None
        if norm(e) == "total":
            tot_af = af
        filas.append([grupo or "TOTAL", e, part, jorn, tasa, af])
    out = [f + [f[5] / tot_af * 100 if f[5] else None] for f in filas]
    guardar("12_ss_tasas_por_1000_afiliados_2026.csv", out,
            ["grupo", "categoria", "participantes", "jornadas", "jornadas_por_1000_afiliados",
             "afiliados_implicitos", "pct_entre_afiliados"])
    # serie mensual SS-7 (CCAA) y SS-8 (secciones) tal cual
    meses = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre")
    for h, nom in (("HUE-SS-7", "13_ss_tasa_mensual_ccaa_2026.csv"), ("HUE-SS-8", "14_ss_tasa_mensual_secciones_2026.csv")):
        tt = Hoja(S26, h)
        cab, rows = None, []
        for r in tt.filas:
            textos = [str(c).strip() for c in r if c not in (None, "") and not esnum(c)]
            if cab is None and textos and textos[0].upper().startswith("TOTAL HUELGAS"):
                cab = ["mes"] + textos
            e, raw = lab(r)
            if e in meses and cab:
                rows.append([raw] + [num(c) for c in r if c not in (None, "") and (esnum(c) or str(c).strip() == ".")][:len(cab) - 1])
        guardar(nom, rows, cab)


if __name__ == "__main__":
    larga = serie_larga()
    conflictos(larga)
    convocantes()
    sectores()
    territorio()
    ss_evolucion()
    ss_perfil()
    ss_sector_division()
    ss_territorio()
    ss_tasas_2026()
    print("\nAVISOS (%d):" % len(avisos))
    for a in avisos:
        print("  -", a)
