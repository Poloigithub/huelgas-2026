"""Genera ../data/huelgas.json para la web a partir de las series de analisis/series/.
Uso (desde analisis/): python3 scripts/datos_web.py
Todo lo que muestra la web sale de este fichero: no hay cifras escritas a mano en el JavaScript."""
import json, os, sys, math, re
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from indicadores import cargar, BASE

S = os.path.join(BASE, "series")
OUT = os.path.join(os.path.dirname(BASE), "data", "huelgas.json")
rd = lambda n: pd.read_csv(os.path.join(S, n))


def limpio(o):
    """Convierte NaN en None y redondea para aligerar el JSON."""
    if isinstance(o, dict):
        return {str(k): limpio(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [limpio(v) for v in o]
    if isinstance(o, float):
        return None if math.isnan(o) else round(o, 3)
    if hasattr(o, "item"):
        return limpio(o.item())
    return o


def serie(df, cols):
    return {c: df[c].tolist() for c in cols}


d = cargar()
J = {"meta": {"actualizado": "2026-12-02", "conflictos_hasta": "agosto de 2026", "ss_hasta": "octubre de 2026"}}

# 1. evolución larga 1982-2026 (conflictos)
ev = d["evol"].reset_index().rename(columns={"index": "anio"})
J["larga"] = {"anio": ev.anio.tolist(), **serie(ev, ["huelgas", "huelgas_gen", "participantes", "participantes_gen", "jornadas", "jornadas_gen"]),
              "fuente_por_anio": ev.fuente.tolist()}

# hitos BOE
J["hitos"] = rd("27_hitos_boe.csv").to_dict("records")

# 2. Seguridad Social 2012-2026 + tasas totales
ss = d["ss"].reset_index()
T = rd("24_tasas_huelga_2012_2026.csv")
tot = T[T.grupo == "Total (ordinarias + generales)"].set_index("anio")
ordi = T[T.grupo == "Solo huelgas ordinarias"].set_index("anio")
J["ss"] = {"anio": ss.anio.tolist(), **serie(ss, ["part_total", "jorn_total", "gen_part", "gen_jorn", "part_temporal", "part_indefinido", "part_fijo_disc"]),
           "afiliados": [tot.loc[y, "afiliados"] for y in ss.anio], "tasa_total": [tot.loc[y, "jornadas_por_1000"] for y in ss.anio],
           "tasa_ordinarias": [ordi.loc[y, "jornadas_por_1000"] for y in ss.anio],
           "part100_total": [tot.loc[y, "participantes_por_100"] for y in ss.anio]}
g = rd("07_ss_huelgas_generales_2012_2026.csv")
J["generales"] = g[g.convocatoria != "TOTAL"][["anio", "convocatoria", "part_total", "jorn_total"]].to_dict("records")

# 3. perfil
pf = rd("19_ss_perfil_evolucion_2018_2026.csv")
J["perfil"] = pf.to_dict("list")
J["perfil_tipo"] = rd("22_perfil_tipo_2026.csv").to_dict("records")
tas = rd("12_ss_tasas_por_1000_afiliados_2026.csv")
J["tasas2026"] = tas.to_dict("records")
J["calibracion"] = rd("25_calibracion_tasas_2026.csv").to_dict("records")

# 4. sexo y edad: tasas y composición de jóvenes
se = T[T.dimension == "Sexo y edad"]
J["sexo_edad"] = {gname: {"anio": q.anio.tolist(), "part100": q.participantes_por_100.tolist(), "jorn1000": q.jornadas_por_1000.tolist(),
                          "participantes": q.participantes.tolist(), "afiliados": q.afiliados.tolist()}
                  for gname, q in se.groupby("grupo")}
J["jovenes"] = rd("21_ss_jovenes_por_sexo_2018_2026.csv").to_dict("list")

# 5. actividad: composición (SS y conflictos) y tasas
ga = rd("18_grupos_actividad.csv")
J["actividad_ss"] = ga[ga.fuente == "Seguridad Social"].pivot(index="grupo", columns="anio", values="pct").round(2).reset_index().to_dict("records")
tc = rd("30_tasas_actividad_2019_2026.csv")
J["actividad_tasa"] = tc.round(2).to_dict("records")
per = rd("29_conf_actividad_por_periodos.csv").rename(columns={"Unnamed: 0": "clave"})
J["periodos_1986"] = per.round(2).to_dict("records")

# 5b. ¿crece el sector o cambia quién hace huelga? (tasas por sector y descomposición)
J["sector_empleo"] = {"tasas": rd("32_tasas_sector_periodos.csv").round(3).to_dict("records"),
                      "descomposicion": rd("33_descomposicion_sector.csv").round(3).to_dict("records"),
                      "ss": rd("34_tasas_sector_ss_2012_2025.csv").round(3).to_dict("records")}

# 6. convocantes
cv = rd("03_convocantes_2000_2025.csv")
J["convocantes"] = {o: {"anio": q.anio.tolist(), "huelgas": q.pct_huelgas.round(2).tolist(), "participantes": q.pct_participantes.round(2).tolist(),
                        "jornadas": q.pct_jornadas.round(2).tolist()} for o, q in cv.groupby("convocante")}

# 7. motivos, ámbito, duración, resultado (conflictos, por año)
kc = d["kconf"].reset_index().rename(columns={"index": "anio"})
J["ambito"] = serie(kc, ["anio", "pct_huelgas_negc", "pct_huelgas_nolab", "pct_huelgas_publico", "pct_part_publico", "pct_huelgas_empresa",
                         "pct_part_sector", "pct_d1", "pct_dnt", "pct_huelgas_acuerdo", "jornadas_por_participante"])
conf = rd("02_conflictos_anual_2000_2026.csv").set_index("anio")
P2 = [(2000, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026)]
pp = []
for a, b in P2:
    q = conf.loc[a:b]
    pp.append({"periodo": f"{a}–{b}" if b < 2026 else f"{a}–2026*",
               "pub_part": q.pub_participantes.sum() / (q.priv_participantes + q.pub_participantes + q.mix_participantes).sum() * 100,
               "pub_huelgas": q.pub_huelgas.sum() / (q.priv_huelgas + q.pub_huelgas + q.mix_huelgas).sum() * 100,
               "emp_huelgas": q.emp_huelgas.sum() / (q.huelgas - q.gen_huelgas).sum() * 100,
               "sec_part": q.sec_participantes.sum() / (q.participantes - q.gen_participantes).sum() * 100})
J["ambito_periodos"] = pp

# 8. territorio
tr = rd("05_territorio_conflictos_2000_2026.csv")
cca = tr[tr.nivel == "ccaa"].pivot(index="anio", columns="territorio", values="huelgas")
sh = cca.div(cca.sum(axis=1), axis=0) * 100
J["ccaa_peso"] = {"periodo_a": "2000–2009", "periodo_b": "2016–2025",
                  "a": sh.loc[2000:2009].mean().round(2).to_dict(), "b": sh.loc[2016:2025].mean().round(2).to_dict()}
cct = T[T.dimension == "Comunidad autónoma"].pivot(index="grupo", columns="anio", values="jornadas_por_1000").round(2)
J["ccaa_tasa"] = cct.reset_index().to_dict("records")
prov = tas[tas.grupo.str.startswith("COMUNIDADES") & ~tas.categoria.str.isupper()][["categoria", "participantes", "jornadas", "jornadas_por_1000_afiliados"]]
J["provincias2026"] = prov.sort_values("jornadas_por_1000_afiliados", ascending=False).to_dict("records")
cs = tr[tr.territorio == "Castellón"].sort_values("anio")
st = d["ss_terr"]; cs2 = st[st.territorio == "Castellón"].sort_values("anio")
ctasa = T[(T.dimension == "Provincia")].pivot(index="anio", columns="grupo", values="jornadas_por_1000")
J["castellon"] = {"conf": cs[["anio", "huelgas", "participantes", "jornadas"]].to_dict("list"),
                  "ss": cs2[["anio", "participantes", "jornadas"]].to_dict("list"),
                  "tasa": {k: {"anio": ctasa.index.tolist(), "valor": ctasa[k].tolist()} for k in ("Castellón", "Valencia", "Alicante")},
                  "tasa_cv": {"anio": cct.columns.tolist(), "valor": cct.loc["C. Valenciana"].tolist()},
                  "tasa_es": {"anio": tot.index.tolist(), "valor": tot.jornadas_por_1000.tolist()}}

# 1b. gobiernos (fecha de toma de posesión del presidente del Gobierno; Sánchez en funciones desde el cese del 30-11-2026,
#     Real Decreto 1084/2026, BOE-A-2026-25185, tras las elecciones del 29-11-2026)
J["gobiernos"] = [
    {"inicio": "1981-02-26", "fin": "1982-12-02", "presidente": "Calvo-Sotelo", "partido": "UCD"},
    {"inicio": "1982-12-02", "fin": "1996-05-05", "presidente": "González", "partido": "PSOE"},
    {"inicio": "1996-05-05", "fin": "2004-04-17", "presidente": "Aznar", "partido": "PP"},
    {"inicio": "2004-04-17", "fin": "2011-12-21", "presidente": "Zapatero", "partido": "PSOE"},
    {"inicio": "2011-12-21", "fin": "2018-06-02", "presidente": "Rajoy", "partido": "PP"},
    {"inicio": "2018-06-02", "fin": None, "presidente": "Sánchez", "partido": "PSOE"},
]

# 1c. huelgas generales que la estadística de conflictos no recoge, con el dato de la Seguridad Social:
#     29-M y 14-N de 2012 (excluidas expresamente) y todas desde 2017 (la estadística deja de incluir generales).
#     El 29-S de 2010 tampoco está en conflictos y la Seguridad Social no tiene datos antes de 2012.
gc = g[g.convocatoria != "TOTAL"]
fecha_conv = lambda c: re.sub(r"^(\d+) ", r"\1 de ", c.replace("Conv ", ""))
falt = []
for y in range(2012, 2027):
    q = gc[(gc.anio == y) & (gc.convocatoria.isin(["Conv 29 marzo", "Conv 14 noviembre"]) if y == 2012 else (gc.anio == y))]
    if y == 2012 or y >= 2017:
        falt.append({"anio": y, "participantes": q.part_total.sum(), "jornadas": q.jorn_total.sum(),
                     "convocatorias": [fecha_conv(c) for c in q.convocatoria]})
J["generales_faltan"] = falt
lg = rd("01_serie_larga_1982_2025.csv")
tabla_gen = [{"anio": int(r.anio), "huelga": "Huelgas generales del año (todas)", "participantes": r.participantes_generales,
              "jornadas": r.jornadas_generales, "fuente": "Conflictos"} for r in lg.itertuples() if r.participantes_generales and r.participantes_generales > 0]
tabla_gen += [{"anio": int(r.anio), "huelga": fecha_conv(r.convocatoria), "participantes": r.part_total, "jornadas": r.jorn_total,
               "fuente": "Seguridad Social"} for r in gc.itertuples()]
J["generales_tabla"] = sorted(tabla_gen, key=lambda r: (r["anio"], r["fuente"]))

# 5c. edad en tramos de cinco años: tasas oficiales de 2026 (HUE-SS-5, ambos sexos)
ed = tas[tas.grupo == "EDAD"]
J["edad_quinq_2026"] = [{"tramo": r.categoria.replace("DE ", "").replace(" AÑOS", "").replace(" A ", "–").replace(" Y MÁS", " y más"),
                         "participantes": r.participantes, "jornadas": r.jornadas, "jorn1000": r.jornadas_por_1000_afiliados,
                         "part100": r.participantes / r.afiliados_implicitos * 100, "afiliados": r.afiliados_implicitos} for r in ed.itertuples()]

# 7b. empleo por gran sector (afiliados del Régimen General y Minería del Carbón, media anual), 1986-2025
J["empleo_sector"] = rd("31_afiliacion_rg_sector_1986_2025.csv").to_dict("list")

# 11b. Comunitat Valenciana en 2026: acumulado mensual por provincia, tasa mensual (CV, España y educación) y comparación
cvm = rd("35_ss_cv_acumulado_mensual_2026.csv")
mc = rd("13_ss_tasa_mensual_ccaa_2026.csv"); ms = rd("14_ss_tasa_mensual_secciones_2026.csv")
J["cv2026"] = {"meses": mc.mes.tolist(),
               "acum": {p: q.sort_values("mes_num")[["participantes_acum", "jornadas_acum"]].to_dict("list") for p, q in cvm.groupby("provincia")},
               "tasa_mes_cv": mc["Comunitat Valenciana"].tolist(), "tasa_mes_es": mc["TOTAL HUELGAS"].tolist(),
               "tasa_mes_educ": ms["Q - Educación"].tolist(),
               "provincias": [{"provincia": r.categoria, "participantes": r.participantes, "jornadas": r.jornadas, "afiliados": r.afiliados_implicitos,
                               "jorn1000": r.jornadas_por_1000_afiliados} for r in tas[tas.categoria.isin(["Castellón", "Valencia", "Alicante"])].itertuples()]}

# 9. dos fuentes
J["dos_fuentes"] = {"anio": list(range(2012, 2026)),
                    "conflictos": [ev.set_index("anio").loc[y, "participantes_ord"] for y in range(2012, 2026)],
                    "ss": [d["ss"].loc[y, "part_total"] for y in range(2012, 2026)]}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as fh:
    json.dump(limpio(J), fh, ensure_ascii=False, separators=(",", ":"))
print(OUT, os.path.getsize(OUT) // 1024, "KB")
