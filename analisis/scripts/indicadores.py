"""Carga las series de ./series y calcula los indicadores del informe (pandas)."""
import os
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(BASE, "series")


def rd(n):
    return pd.read_csv(os.path.join(S, n))


def cargar():
    d = {}
    larga = rd("01_serie_larga_1982_2025.csv").set_index("anio")
    conf = rd("02_conflictos_anual_2000_2026.csv").set_index("anio")

    # --- evolución larga: banco de series 1982-1999 + monografías 2000-2025 + 2026 (ene-ago)
    ev = pd.DataFrame(index=range(1982, 2027))
    for col_l, col_c, gen_l, gen_c in (("huelgas", "huelgas", "huelgas_generales", "gen_huelgas"),
                                       ("participantes", "participantes", "participantes_generales", "gen_participantes"),
                                       ("jornadas", "jornadas", "jornadas_generales", "gen_jornadas")):
        ev[col_l] = pd.concat([larga.loc[1982:1999, col_l], conf.loc[2000:2026, col_c]])
        ev[col_l + "_gen"] = pd.concat([larga.loc[1982:1999, gen_l], conf.loc[2000:2026, gen_c]])
        ev[col_l + "_ord"] = ev[col_l] - ev[col_l + "_gen"]
    ev["fuente"] = ["banco de series"] * 18 + ["monografía"] * 26 + ["mensual ene-ago (prov.)"]
    d["evol"] = ev

    # --- conflictos: indicadores de estructura (sobre huelgas ordinarias: total - generales)
    c = conf.copy()
    po = c.participantes - c.gen_participantes
    ho = c.huelgas - c.gen_huelgas
    jo = c.jornadas - c.gen_jornadas
    k = pd.DataFrame(index=c.index)
    k["pct_huelgas_empresa"] = c.emp_huelgas / ho * 100
    k["pct_part_sector"] = c.sec_participantes / po * 100
    k["pct_part_empresa"] = c.emp_participantes / po * 100
    inst = c.priv_participantes + c.pub_participantes + c.mix_participantes
    k["pct_part_publico"] = c.pub_participantes / inst * 100
    k["pct_huelgas_publico"] = c.pub_huelgas / (c.priv_huelgas + c.pub_huelgas + c.mix_huelgas) * 100
    k["pct_huelgas_negc"] = c.negc_huelgas / c.huelgas * 100
    k["pct_part_negc"] = c.negc_participantes / c.participantes * 100
    k["pct_huelgas_nolab"] = c.nolab_huelgas / c.huelgas * 100
    k["pct_huelgas_acuerdo"] = c.acu_huelgas / c.term_huelgas * 100
    k["pct_part_acuerdo"] = c.acu_participantes / c.term_participantes * 100
    durs = ["d1", "d2_5", "d6_10", "d11_20", "d21_30", "d30", "dnt"]
    tot_d = sum(c[x + "_huelgas"] for x in durs)
    for x in durs:
        k["pct_" + x] = c[x + "_huelgas"] / tot_d * 100
    k["jornadas_por_participante"] = jo / po
    k["participantes_por_huelga"] = po / ho
    d["conf"] = c
    d["kconf"] = k

    # --- sectores (conflictos), % de participantes ordinarios
    s = rd("04_sectores_conflictos_2000_2026.csv").set_index("anio")
    ks = pd.DataFrame(index=s.index)
    for x in ("agrario", "industria", "construccion", "servicios", "educacion", "sanidad"):
        ks["pct_part_" + x] = s[x + "_participantes"] / po * 100
        ks["pct_jorn_" + x] = s[x + "_jornadas"] / jo * 100
        ks["pct_huelgas_" + x] = s[x + "_huelgas"] / ho * 100
    d["sect"] = s
    d["ksect"] = ks

    # --- convocantes
    d["conv"] = rd("03_convocantes_2000_2025.csv")

    # --- territorio
    t = rd("05_territorio_conflictos_2000_2026.csv")
    d["terr"] = t

    # --- Seguridad Social
    ss = rd("06_ss_ordinarias_contrato_2012_2026.csv").set_index("anio")
    gen = rd("07_ss_huelgas_generales_2012_2026.csv")
    gt = gen[gen.convocatoria == "TOTAL"].set_index("anio")
    ss["gen_part"] = gt.part_total
    ss["gen_jorn"] = gt.jorn_total
    ss["part_con_gen"] = ss.part_total + ss.gen_part
    ss["jorn_con_gen"] = ss.jorn_total + ss.gen_jorn
    ss["pct_temporal_ord"] = ss.part_temporal / ss.part_total * 100
    d["ss"] = ss
    d["ss_gen"] = gen
    d["ss_sector"] = rd("08_ss_ordinarias_sector_2012_2026.csv").set_index("anio")
    p = rd("09_ss_perfil_2019_2026.csv").set_index("anio")
    kp = pd.DataFrame(index=p.index)
    kp["pct_mujeres"] = p.part_mujeres / p.part_total * 100
    kp["pct_extranjeros"] = p.extranjeros / p.part_total * 100
    edades = [c_ for c_ in p.columns if c_.startswith("edad_")]
    for e in edades:
        kp["pct_" + e] = p[e] / p.part_total * 100
    kp["pct_menos30"] = p[edades[:3]].sum(axis=1) / p.part_total * 100
    kp["pct_30_49"] = p[edades[3:7]].sum(axis=1) / p.part_total * 100
    kp["pct_50mas"] = p[edades[7:]].sum(axis=1) / p.part_total * 100
    for x in ("indef_completa", "indef_parcial", "fijo_discontinuo", "temp_completa", "temp_parcial", "otros"):
        kp["pct_" + x] = p["contr_" + x] / p.part_total * 100
    d["perfil"] = p
    d["kperfil"] = kp
    es = rd("10_ss_educacion_sanidad_2019_2026.csv").set_index("anio")
    es["pct_educacion"] = es.part_85_educacion / es.part_total * 100
    es["pct_sanidad"] = (es.part_86_sanitarias + es.part_87_residencias + es.part_88_serv_sociales) / es.part_total * 100
    d["ss_edsan"] = es
    d["ss_terr"] = rd("11_ss_territorio_2019_2026.csv")
    d["tasas"] = rd("12_ss_tasas_por_1000_afiliados_2026.csv")
    return d


if __name__ == "__main__":
    d = cargar()
    pd.set_option("display.width", 220, "display.max_columns", 30)
    print(d["evol"].loc[[1988, 1994, 2002, 2012, 2019, 2025, 2026]])
    print(d["kconf"].round(1))
    print(d["ksect"][["pct_part_industria", "pct_part_servicios", "pct_part_educacion", "pct_part_sanidad"]].round(1))
    print(d["kperfil"].round(1).T)
    print(d["ss_edsan"].round(1))
    print(d["ss"][["part_total", "gen_part", "part_con_gen", "pct_temporal_ord"]])
