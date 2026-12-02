"""Descargas complementarias a descargar.sh (todas públicas, del MITES):
  1. Afiliados en huelga, publicación de diciembre 2019-2025 (hue_SS_12_YY.xls): cruces por sexo y edad,
     contrato, división de actividad y comunidad que no están en las monografías.
  2. Banco de series de huelgas (expinterweb, ESTADISTICA=32): totales anuales 1982-2025 y fichero CNAE-93 (32.xls).
  3. Banco de series de afiliación (ESTADISTICA=60): denominadores por régimen, sexo y edad, provincia y división.
El servidor limita cada consulta a 150 columnas, por eso provincia y división se piden por régimen.
Uso (desde analisis/): python3 scripts/descargar_extra.py
"""
import os, subprocess

CA = "certs/bundle.pem"
D = "datos"


def get(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return
    r = subprocess.run(["curl", "-sS", "--cacert", CA, "-o", dest, "-w", "%{http_code}", url], capture_output=True, text=True)
    print(r.stdout, dest)


# 1. publicaciones de diciembre de afiliados en huelga
for y in range(19, 26):
    get(f"https://www.mites.gob.es/estadisticas/hue/hue{y}dicpublicacion/hue_SS_12_{y}.xls", f"{D}/ss_dic/hue_SS_12_{y}.xls")

# 2. banco de series de huelgas
WF = "https://expinterweb.mites.gob.es/ibi_apps/WFServlet?IBIF_ex=SEFCNT01&VTIP_LLA=R&VINC_INF=&INFORME=NO&sel_10=0&URL_INTERNET=INTERNET"
get("https://expinterweb.mites.gob.es/series/32.xls", f"{D}/series_largas/32_CNAE93.xls")
get("https://expinterweb.mites.gob.es/series/pdf/32-FyN.pdf", f"{D}/series_largas/32-FyN.pdf")
anyos = "&".join(f"ANYO={y}" for y in range(1982, 2027))
for v in ("18", "19", "20"):   # huelgas, participantes, jornadas; acumulado a diciembre por tipo de huelga
    get(WF + "&OPC_PAD=19&OPC_PRN=2&LGRUPOS=%20%20%20%20%20%20%202&TIENEGEO=N&ESTADISTICA=32"
        f"&SELANA=00000000000{v}&SELCLA=0000000000074&SEL1RES=277&SEL1RES=278&SEL2RES=275&SEL2RES=1410&SEL2RES=1411&SEL2RES=276"
        f"&{anyos}&VAL_PER_INF=12&TIP_FOR=HTM&INFORME1=SI", f"{D}/series_largas/serie_{v}.htm")

# 3. banco de series de afiliación
meses = "&".join(f"VAL_PER_INF={m}" for m in range(1, 13))
an = lambda a, b: "&".join(f"ANYO={y}" for y in range(a, b + 1))
AF = WF + "&OPC_PAD=10&OPC_PRN=1&ESTADISTICA=60&SELANA=0000000000001&TIP_FOR=HTM&INFORME1=SI"
consultas = {
    "regimenes_2012_2026": ("1", 1, "N", "&".join(f"SEL1RES={c}" for c in range(933, 947)) + "&" + an(2012, 2026)),
    "sexo_edad_2018_2026": ("5", 3, "N", "&".join(f"SEL1RES={c}" for c in range(185, 190)) + "&" +
                            "&".join(f"SEL2RES={c}" for c in (936, 937, 941, 944)) + "&SEL3RES=28&SEL3RES=29&SEL3RES=30&" + an(2018, 2026)),
}
geo = "&".join(f"GEO={g:02d}" for g in range(1, 53)) + "&GEO=57"
for reg in (936, 938, 941, 945):
    consultas[f"provincia_{reg}_2019_2026"] = ("6", 1, "S", f"SEL1RES={reg}&{geo}&" + an(2019, 2026))
for reg in (936, 944):
    consultas[f"division_{reg}_2019_2025"] = ("4", 2, "N", "&".join(f"SEL1RES={c}" for c in range(844, 933)) + f"&SEL2RES={reg}&" + an(2019, 2025))
for nombre, (cla, lg, tgeo, extra) in consultas.items():
    get(AF + f"&SELCLA=000000000000{cla}&LGRUPOS=%20%20%20%20%20%20%20{lg}&TIENEGEO={tgeo}&{extra}&{meses}",
        f"{D}/afiliacion/{nombre}.htm")
get("https://expinterweb.mites.gob.es/series/pdf/60-FyN.pdf", f"{D}/afiliacion/60-FyN.pdf")
# afiliación por sector: fichero CNAE-93 (hoja AFI-2, Régimen General y Minería del Carbón por rama, 1985-2008)
# y serie actual por sector del mismo régimen (1995-2025)
get("https://expinterweb.mites.gob.es/series/60.xls", f"{D}/afiliacion/60_CNAE93.xls")
get(AF + "&SELCLA=0000000000003&LGRUPOS=%20%20%20%20%20%20%202&TIENEGEO=N&SEL1RES=936"
    "&SEL2RES=6&SEL2RES=164&SEL2RES=7&SEL2RES=166&SEL2RES=9&" + an(1995, 2025) + f"&{meses}", f"{D}/afiliacion/sector_936_1995_2025.htm")
print("hecho")
