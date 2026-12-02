"""Escribe ./informe/informe-huelgas.md a partir de las series y los gráficos."""
import json, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from indicadores import cargar, BASE

d = cargar()
G = {g["id"]: g for g in json.load(open(os.path.join(BASE, "informe", "graficos.json")))}
ev, kc, ks, ss, kp, p = d["evol"], d["kconf"], d["ksect"], d["ss"], d["kperfil"], d["perfil"]
tas = d["tasas"].set_index("categoria")
es_ = d["ss_edsan"]
cv = d["conv"]
tr, st = d["terr"], d["ss_terr"]


def n(x, dec=0):
    if x is None or x != x:
        return "—"
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pc(x, dec=1):
    return "—" if x is None or x != x else n(x, dec) + " %"


def fig(i):
    g = G[i]
    t = f"![{g['titular']}]({g['png']})\n\n*{g['fuente']}*"
    if g["nota"]:
        t += f" *{g['nota']}*"
    return t + "\n"


def tabla(cab, filas):
    out = "| " + " | ".join(cab) + " |\n|" + "|".join("---" if i == 0 else "---:" for i in range(len(cab))) + "|\n"
    for f in filas:
        out += "| " + " | ".join(str(x) for x in f) + " |\n"
    return out


def conv(o, y, c="pct_huelgas"):
    q = cv[(cv.convocante == o) & (cv.anio == y)]
    return q[c].iloc[0] if len(q) else float("nan")


M = []
w = M.append

w("# Evolución de las huelgas en España, 1982–2026")
w("*Análisis de la Estadística de Huelgas y Cierres Patronales del Ministerio de Trabajo y Economía Social (MITES). "
  "Datos descargados el 1 de diciembre de 2026. Los datos de 2026 son provisionales (conflictos hasta agosto; "
  "afiliados en huelga hasta octubre).*\n")

# ---------------------------------------------------------------- resumen
w("## Resumen\n")
w(f"- **Menos huelgas, más jornadas.** Se ha pasado de más de 1.000 huelgas al año hasta 1993 a entre "
  f"{n(ev.loc[2014:2025,'huelgas'].min())} y {n(ev.loc[2014:2025,'huelgas'].max())} desde 2014. Al mismo tiempo, 2026 ya es, con diez meses, "
  f"el año con más jornadas perdidas en huelgas ordinarias según la Seguridad Social desde que existe esa serie (2012): "
  f"**{n(ss.loc[2026,'jorn_total'])}**, un {n((ss.loc[2026,'jorn_total']/ss.loc[2012,'jorn_total']-1)*100)} % más que en 2012.")
w(f"- **La huelga se ha feminizado y se ha hecho pública y de servicios.** En 2026 el {pc(kp.loc[2026,'pct_mujeres'])} "
  f"de quienes hacen huelga son mujeres, cuando son el {pc(tas.loc['Mujeres','pct_entre_afiliados'])} de las personas afiliadas. "
  f"La educación aporta el {pc(es_.loc[2026,'pct_educacion'],0)} de los participantes y la sanidad y los servicios sociales "
  f"el {pc(es_.loc[2026,'pct_sanidad'],0)}.")
w(f"- **Comités frente a sindicatos.** Los comités de empresa convocan el {pc(conv('comites',2025),0)} de las huelgas, pero reúnen "
  f"solo el {pc(conv('comites',2025,'pct_participantes'),0)} de los participantes. CCOO ({pc(conv('CCOO',2025,'pct_participantes'),0)}) "
  f"y UGT ({pc(conv('UGT',2025,'pct_participantes'),0)}) están detrás de las huelgas más numerosas. "
  f"ELA ha pasado de convocar el {pc(conv('ELA',2014),0)} de las huelgas en 2014 a más del 12 % todos los años desde 2017.")
w(f"- **Más conflicto por convenio y menos acuerdos.** La negociación colectiva motiva el {pc(kc.loc[2026,'pct_huelgas_negc'],0)} "
  f"de las huelgas de 2026, frente a un tercio en la década de 2000. Solo el {pc(kc.loc[2025,'pct_huelgas_acuerdo'],0)} "
  f"de las huelgas terminadas en 2025 acabó con acuerdo, frente al 40 % de media en 2000–2009.")
w(f"- **Castellón.** En 2026 es la tercera provincia española por intensidad huelguística "
  f"({n(tas.loc['Castellón','jornadas_por_1000_afiliados'],1)} jornadas por cada 1.000 afiliados), tras Álava y Gipuzkoa, "
  f"con {n(st[(st.anio==2026)&(st.territorio=='Castellón')].jornadas.iloc[0])} jornadas no trabajadas. Es seis veces más que en 2024.")
w(f"- **Perfil tipo y jóvenes.** La persona que más se repite es una mujer de 30 a 49 años, española, con indefinido a jornada completa y de la "
  f"educación o la sanidad. Las mujeres de 30 a 49 años son por sí solas el 38 % de los huelguistas de 2026. Entre los jóvenes (16–29) hay aún más mujeres que entre los mayores, "
  f"salvo en el tramo de 16 a 24 años; los hombres jóvenes paran más días por huelga que las mujeres jóvenes todos los años.")
w("- **Tasas por grupo.** Con la afiliación como denominador (2012–2026), los menores de 25 hacen entre 2 y 7 veces menos huelga que los de 25 a 54, "
  "y entre ellos las chicas paran más a menudo que los chicos casi todos los años. En proporción a su plantilla, el metal es el sector más huelguístico "
  "en la mitad de los años; la educación lo supera en 2025 y 2026.")
w("- **Las dos fuentes no se pueden sumar ni comparar entre sí.** Cada indicador de este informe se compara "
  "solo dentro de su propia fuente (véase «Limitaciones metodológicas»).\n")

# ---------------------------------------------------------------- fuentes
w("## Fuentes y cobertura\n")
w("El informe utiliza dos operaciones estadísticas distintas del MITES, que **no deben mezclarse**:\n")
w(tabla(["", "Conflictos desarrollados", "Afiliados en huelga (Seguridad Social)"], [
    ["Quién informa", "Autoridades laborales (comunicación de la huelga)", "Registros de cotización a la Seguridad Social"],
    ["Unidad", "Huelga: participantes y jornadas", "Persona afiliada en situación de huelga"],
    ["Huelgas generales", "Incluidas como categoría aparte en 2000–2013 (salvo el 29-S de 2010 y el 29-M y el 14-N de 2012). Desde 2017 se excluyen, igual que las huelgas de sector de ámbito estatal", "Incluidas y desglosadas por convocatoria"],
    ["Variables", "Ámbito, motivación, convocantes, duración, resultado, sector, comunidad y provincia", "Sexo, edad, nacionalidad, contrato, sector, comunidad y provincia de cotización"],
    ["Desde", "1982 (banco de series); 2000 con detalle", "2012 (contrato y sector); 2019 (sexo, edad y nacionalidad); 2022 (provincia); 2026 (tasas por 1.000 afiliados)"],
    ["Último dato", "Agosto de 2026", "Octubre de 2026"],
]))
w("Disponibilidad por variable:\n")
w(tabla(["Variable", "Fuente", "Primer año", "Último año", "Observaciones"], [
    ["Huelgas, participantes y jornadas", "Conflictos", "1982", "ago 2026", "Huelgas generales separadas desde 1986"],
    ["Ámbito, sector institucional y motivación", "Conflictos", "2000", "ago 2026", ""],
    ["Convocantes", "Conflictos", "2000", "2025", "CGT y CIG solo desde 2014; sin datos de 2026"],
    ["Duración y resultado", "Conflictos", "2000", "2025", "Sin datos de 2026; salto de serie en 2014"],
    ["Sector y rama o división", "Conflictos", "2000", "ago 2026", "CNAE-93 hasta 2008, CNAE-2009 desde 2009 y CNAE 2025 en 2026"],
    ["Comunidad autónoma y provincia", "Conflictos", "2000", "ago 2026", "Por repercusión territorial"],
    ["Tipo de contrato y gran sector", "Seguridad Social", "2012", "oct 2026", ""],
    ["Sexo, edad y nacionalidad", "Seguridad Social", "2019", "oct 2026", "2019–2021 en las publicaciones de diciembre; en las monografías desde 2022"],
    ["Comunidad autónoma", "Seguridad Social", "2019", "oct 2026", ""],
    ["Provincia", "Seguridad Social", "2022", "oct 2026", ""],
    ["Jornadas por 1.000 afiliados (oficial)", "Seguridad Social", "2026", "oct 2026", "Permite deducir el peso de cada grupo entre las personas afiliadas"],
    ["Tasas por grupo (cálculo propio)", "SS + afiliación", "2012", "oct 2026", "Total desde 2012; sexo y edad desde 2018; actividad y comunidad desde 2019; provincia desde 2022"],
    ["Sector y rama, serie larga", "Conflictos", "1986", "2008", "Fichero CNAE-93 del banco de series; empalma con las monografías"],
]))
w("No hay datos descargables anteriores a 1982. El anuario del Ministerio solo enlaza ediciones desde 2001.\n")
HB = pd.read_csv(os.path.join(BASE, "series", "27_hitos_boe.csv"))
w("**Hitos normativos.** Algunos gráficos marcan con una línea punteada la fecha de normas clave, verificadas en el BOE. Se indican como "
  "referencia temporal, no como causa. Solo en 2012 la propia estadística vincula huelgas generales concretas con normas (nota 1 de HUE-SS-E2).\n")
w(tabla(["Fecha", "Norma", "BOE"], [[r.fecha, r.norma, f"[{r.boe_id}]({r.url})"] for r in HB.itertuples()]))

# ---------------------------------------------------------------- 1 evolución
w("## 1. Evolución general\n")
w(fig("g01_jornadas_1982_2026"))
w(f"La serie larga, de 1982 a 2026, muestra dos épocas. Hasta mediados de los noventa las huelgas generales "
  f"(14-D de 1988, 28-M de 1992 y 27-E de 1994) movilizaron a entre 3,8 y 5 millones de participantes cada una. "
  f"Además, la conflictividad ordinaria superaba con frecuencia los 2 millones de jornadas anuales. Desde 2005 ningún año llega "
  f"a 1,6 millones de jornadas en la estadística de conflictos. Hay que tener en cuenta que esta estadística dejó fuera el 29-S de 2010 "
  f"y el 29-M y el 14-N de 2012 y que, desde 2017, excluye todas las huelgas generales y las huelgas de sector de ámbito estatal.\n")
w(fig("g02_huelgas_1982_2026"))
filas = []
for y in list(range(1982, 2000, 3)) + list(range(2000, 2027)):
    r = ev.loc[y]
    filas.append([y if y < 2026 else "2026 (ene–ago)", n(r.huelgas), n(r.participantes), n(r.jornadas),
                  n(r.participantes_gen) if y >= 1986 else "—", n(r.jornadas_gen) if y >= 1986 else "—"])
w("**Tabla 1. Conflictos desarrollados (de 1982 a 1997, un año de cada tres)**\n")
w(tabla(["Año", "Huelgas", "Participantes", "Jornadas", "Participantes en h. generales", "Jornadas en h. generales"], filas))
w("*Fuente: MITES, banco de series (1982–1999) y monografías (2000–2025); mensual de agosto de 2026. Las columnas de generales "
  "indican qué parte del total corresponde a huelgas generales incluidas en la estadística.*\n")
w("Según la Seguridad Social, que sí recoge todas las huelgas generales, las grandes convocatorias recientes son el 29-M y el 14-N de 2012 "
  "(959.079 y 726.006 participantes), los 8-M de 2018 y 2019 (364.049 y 337.579), el 15-O de 2025 en apoyo a Palestina (96.028) y "
  "el 17-M de 2026 en el País Vasco y Navarra (76.327).\n")
w(fig("g03_ss_participantes_2012_2026"))
w(fig("g04_ss_jornadas_ordinarias_2012_2026"))
filas = [[y if y < 2026 else "2026 (ene–oct)", n(r.part_total), n(r.jorn_total), n(r.gen_part), n(r.gen_jorn), n(r.part_con_gen), n(r.jorn_con_gen)]
         for y, r in ss.iterrows()]
w("**Tabla 2. Afiliados a la Seguridad Social en huelga**\n")
w(tabla(["Año", "Participantes (ordinarias)", "Jornadas (ordinarias)", "Participantes (generales)", "Jornadas (generales)",
         "Participantes (total)", "Jornadas (total)"], filas))
w("*Fuente: MITES, hue_SS_10_26 (HUE-SS-E1 y HUE-SS-E3), versión de noviembre de 2026.*\n")
gen = d["ss_gen"]
gl = gen[gen.convocatoria != "TOTAL"]
w("**Tabla 3. Huelgas generales según la Seguridad Social**\n")
w(tabla(["Año", "Convocatoria", "Participantes", "Jornadas"],
        [[r.anio, r.convocatoria.replace("Conv ", ""), n(r.part_total), n(r.jorn_total)] for r in gl.itertuples()]))
w("*Fuente: MITES, HUE-SS-E3. Las notas oficiales identifican, entre otras: 29 de marzo y 14 de noviembre de 2012 (reforma laboral y ajustes); "
  "3 de octubre y 8 de noviembre de 2017 (Cataluña); 8 de marzo (huelga feminista); 30 de enero de 2020 (País Vasco y Navarra); "
  "27 de septiembre de 2024 y 15 de octubre de 2025 (Palestina); 29 de mayo de 2025 (Comunitat Valenciana); 17 de marzo de 2026 (País Vasco y Navarra).*\n")

# ---------------------------------------------------------------- 2 perfil
w("## 2. Quién hace huelga: evolución del perfil\n")
w("La Seguridad Social publica el perfil de quienes hacen huelga desde 2019 (incluye las huelgas generales). "
  "Para comparar con el conjunto de las personas afiliadas solo hay tasas por 1.000 afiliados en 2026. De ellas se deduce el peso "
  "de cada grupo entre los afiliados como jornadas ÷ tasa × 1.000.\n")
w(fig("g06_mujeres_2019_2026"))
w(f"Las mujeres son mayoría en todos los años con datos, con mínimos en torno al 50 % (2020, 2022 y 2024) y máximos "
  f"cuando paran la educación y la sanidad o hay huelga feminista: el 8-M de 2019 ({pc(kp.loc[2019,'pct_mujeres'])}) y 2026 "
  f"({pc(kp.loc[2026,'pct_mujeres'])}). En 2026 las mujeres pierden {n(tas.loc['Mujeres','jornadas_por_1000_afiliados'],1)} jornadas por cada "
  f"1.000 afiliadas; los hombres, {n(tas.loc['Hombres','jornadas_por_1000_afiliados'],1)}.\n")
w(fig("g07_edad_2019_2026"))
w(fig("g08_extranjeros_2019_2026"))
w(fig("g09_contrato_2026"))
w(fig("g10_temporales_2012_2026"))
filas = []
for y in kp.index:
    k = kp.loc[y]
    filas.append([y if y < 2026 else "2026 (ene–oct)", n(p.loc[y, "part_total"]), pc(k.pct_mujeres), pc(k.pct_menos30), pc(k.pct_30_49), pc(k.pct_50mas),
                  pc(k.pct_extranjeros), pc(k.pct_indef_completa), pc(k.pct_temp_completa)])
af = lambda c: tas.loc[c, "pct_entre_afiliados"]
filas.append(["*Afiliados 2026*", "—", pc(af("Mujeres")),
              pc(sum(af(c) for c in ("DE 16 A 19 AÑOS", "DE 20 A 24 AÑOS", "DE 25 A 29 AÑOS"))),
              pc(sum(af(c) for c in ("DE 30 A 34 AÑOS", "DE 35 A 39 AÑOS", "DE 40 A 44 AÑOS", "DE 45 A 49 AÑOS"))),
              pc(sum(af(c) for c in ("DE 50 A 54 AÑOS", "DE 55 A 59 AÑOS", "DE 60 A 64 AÑOS", "DE 65 Y MÁS AÑOS"))),
              pc(af("Extranjeros")), pc(af("Indefinido Tiempo Completo")), pc(af("Temporal Tiempo Completo"))])
w("**Tabla 4. Perfil de los participantes (Seguridad Social, con huelgas generales)**\n")
w(tabla(["Año", "Participantes", "Mujeres", "< 30 años", "30–49", "50 y más", "Extranjeros", "Indefinido completa", "Temporal completa"], filas))
w("*Fuente: MITES, HUE-SS-R1 y R2 (diciembre de 2019 a 2021 y octubre de 2026) y HUE-SS-I (monografías de 2022 a 2025). Fila de afiliados: deducida de HUE-SS-5.*\n")
w(f"El perfil tipo es una mujer de 30 a 49 años, española, con contrato indefinido a jornada completa. Los menores de 30 años son el "
  f"{pc(kp.loc[2026,'pct_menos30'])} de quienes hacen huelga, frente al "
  f"{pc(sum(af(c) for c in ('DE 16 A 19 AÑOS','DE 20 A 24 AÑOS','DE 25 A 29 AÑOS')))} de los afiliados. Los extranjeros son un 13 % estable, "
  f"por debajo de su peso entre los afiliados ({pc(af('Extranjeros'))}). Los contratos a tiempo parcial y los fijos discontinuos "
  f"están muy infrarrepresentados. En cambio, el temporal a jornada completa pesa casi el doble entre quienes hacen huelga que entre los afiliados, "
  f"con {n(tas.loc['Temporal Tiempo Completo','jornadas_por_1000_afiliados'],1)} jornadas por 1.000 afiliados, la tasa más alta de todos los contratos. "
  f"Es coherente con el peso de la educación en 2026, pero los datos publicados no cruzan contrato y sector.\n")

# ---------------------------------------------------------------- 2.1 evolución año a año
import pandas as pd
pf = pd.read_csv(os.path.join(BASE, "series", "19_ss_perfil_evolucion_2018_2026.csv")).set_index("anio")
ga = pd.read_csv(os.path.join(BASE, "series", "18_grupos_actividad.csv"))
w("### 2.1. El retrato año a año, 2018–2026\n")
w("**La estadística no recoge la profesión.** Ni la Seguridad Social ni la estadística de conflictos clasifican a los huelguistas por ocupación, "
  "grupo de cotización o categoría profesional. La nota metodológica de afiliados enumera estas variables de clasificación: sexo, edad, nacionalidad, "
  "tipo de inactividad, tipo de contrato, ámbito, comunidad o provincia y actividad económica. Por eso, la mejor aproximación a «a qué se dedica» "
  "es la **actividad económica de la empresa por división**, agrupada aquí en 16 grupos reconocibles (educación, sanidad, metal, transporte…). "
  "Hay una limitación importante: la Seguridad Social **no incluye a los funcionarios de Clases Pasivas** (ingresados antes de 2011 en la AGE, la "
  "Administración de Justicia, las Cortes, los transferidos a las comunidades autónomas, los militares…). Por eso infravalora a parte del funcionariado "
  "de mayor edad.\n")
w("El año 2018 se ha **deducido** restando a los datos de 2019 la variación interanual que publica el propio fichero de diciembre de 2019. "
  "El total resultante (517.237 participantes) coincide exactamente con la suma de huelgas ordinarias y generales de 2018 en HUE-SS-E1 y E2.\n")
w(fig("g29_perfil_evolucion_2018_2026"))
filas = []
for y, r in pf.iterrows():
    filas.append([("2018*" if y == 2018 else ("2026 (ene–oct)" if y == 2026 else y)), pc(r.mujeres), n(r.edad_media, 1), pc(r.menos30), pc(r["30_39"]), pc(r["40_49"]),
                  pc(r["50mas"]), pc(r.extranjeros), pc(r.indef_completa), pc(r.temp_completa), pc(r.educ_sanidad)])
w("**Tabla 4b. Evolución del perfil de quien hace huelga (Seguridad Social, con huelgas generales)**\n")
w(tabla(["Año", "Mujeres", "Edad media", "< 30", "30–39", "40–49", "50 y más", "Extranjeros", "Indefinido completa", "Temporal completa",
         "Educación, sanidad y serv. sociales"], filas))
w("*Fuente: MITES, HUE-SS-R1, R2 y SS-3 (diciembre de 2019 a 2021 y octubre de 2026), HUE-SS-I y SS-II (monografías de 2022 a 2025). "
  "*2018 deducido (sin datos de actividad). Edad media estimada con el punto medio de cada tramo de cinco años.*\n")
w(f"Lo que **no** cambia: la edad (media entre {n(pf.edad_media.min(),1)} y {n(pf.edad_media.max(),1)} años, casi igual que la de los afiliados, de "
  f"unos 43), el peso de los extranjeros (13 % todos los años) y el predominio del contrato indefinido a jornada completa (63–79 %). "
  f"Lo que **sí** cambia: el peso de las mujeres, que sube cuando paran la educación, la sanidad o hay huelga feminista "
  f"({pc(pf.loc[2018,'mujeres'])} con el 8-M de 2018; en torno al 50 % en 2020, 2022 y 2024; {pc(pf.loc[2026,'mujeres'])} en 2026). "
  f"Y, sobre todo, **dónde trabaja quien para**.\n")
w(fig("g27_edad_estructura_2018_2026"))
w(fig("g28_edad_media_2018_2026"))
w(f"La estructura de edad es muy estable: entre el 56 % y el 64 % tiene de 30 a 49 años, y los menores de 30 son siempre entre el 6 % y el 13 % "
  f"(un 18 % entre los afiliados). Los dos años en que más pesan las finanzas (2021 y 2024) "
  f"son también los de mayor edad media: 44,7 y 45,1 años. En 2026, con la educación al frente, baja a {n(pf.loc[2026,'edad_media'],1)}, "
  f"por debajo incluso de la media de los afiliados. Ese año crece el tramo de 30 a 39 años ({pc(pf.loc[2026,'30_39'],0)}).\n")

w("### 2.2. En qué trabaja quien hace huelga\n")
w(fig("g30_actividad_ss_2019_2026"))
gs = ga[ga.fuente == "Seguridad Social"].pivot(index="grupo", columns="anio", values="pct")
gs = gs.loc[gs[2026].sort_values(ascending=False).index]
w("**Tabla 4c. Participantes por grupo de actividad, Seguridad Social (% del total, con huelgas generales)**\n")
w(tabla(["Grupo de actividad"] + [str(c) if c < 2026 else "2026*" for c in gs.columns],
        [[g] + [pc(v, 1) for v in r.values] for g, r in gs.iterrows()]))
w("*Fuente: MITES, HUE-SS-3-I (diciembre de 2019 a 2021), HUE-SS-II (2022 a 2025) y HUE-SS-3 (octubre de 2026, CNAE 2025). Divisiones agrupadas: "
  "educación 85; sanidad 86; residencias y servicios sociales 87–88; Administración pública 84; transporte 49–53; metal y vehículos 24–30 y 33; "
  "otra industria y energía 05–23, 31–32 y 35–39; construcción 41–43; comercio 45–47; hostelería 55–56; información y telecomunicaciones 58–63; "
  "finanzas 64–66; actividades profesionales e inmobiliarias 68–75; limpieza, seguridad y servicios a empresas 77–82; cultura, deporte y otros 90–99; "
  "agrario 01–03. *2026: enero–octubre.*\n")
s3 = lambda y: gs.loc[["Metal y vehículos", "Administración pública", "Transporte, logística y correos"], y].sum()
w(f"El cambio de los últimos años es de **actividad**. En 2019 la Administración pública ({pc(gs.loc['Administración pública',2019],0)}), "
  f"la educación ({pc(gs.loc['Educación',2019],0)}) y el metal ({pc(gs.loc['Metal y vehículos',2019],0)}) se repartían la huelga. "
  f"En 2026 la educación sola aporta el {pc(gs.loc['Educación',2026],0)} y, con la sanidad y los servicios sociales, el "
  f"{pc(pf.loc[2026,'educ_sanidad'],0)} (el {pc(pf.loc[2019,'educ_sanidad'],0)} en 2019). El metal, la Administración y el transporte pasan "
  f"del {pc(s3(2019),0)} al {pc(s3(2026),0)}. Los picos de finanzas en 2021 ({pc(gs.loc['Finanzas y seguros',2021],0)}) y 2024 "
  f"({pc(gs.loc['Finanzas y seguros',2024],0)}) son puntuales. Los datos publicados no permiten atribuirlos a una huelga concreta.\n")
w(fig("g31_actividad_conflictos_2009_2026"))
gc = ga[ga.fuente == "Conflictos"]
per = [(2009, 2013), (2014, 2018), (2019, 2022), (2023, 2026)]
cols, tab = [], {}
for a_, b_ in per:
    q = gc[gc.anio.between(a_, b_)]
    nom = f"{a_}–{b_}" if b_ < 2026 else f"{a_}–2026*"
    cols.append(nom)
    tab[nom] = q.groupby("grupo").participantes.sum() / q.groupby("anio").total.first().sum() * 100
tc = pd.DataFrame(tab)
tc = tc.loc[tc[cols[-1]].sort_values(ascending=False).index]
w("**Tabla 4d. Participantes por grupo de actividad, conflictos (% de los participantes en huelgas ordinarias de cada periodo)**\n")
w(tabla(["Grupo de actividad"] + cols, [[g] + [pc(v, 1) for v in r.values] for g, r in tc.iterrows()]))
w("*Fuente: MITES, cuadro I.4.2 (2009–2013), HUE-II.1 (2014–2025) y HUE-4 (2026, hasta agosto). Mismas agrupaciones de divisiones. "
  "La serie por división empieza en 2009, primer año con CNAE-2009. Antes, las ramas CNAE-93 no permiten este detalle de forma comparable.*\n")
w(f"La estadística de conflictos, con una serie más larga, confirma el desplazamiento. El metal y los vehículos (el {pc(tc.loc['Metal y vehículos',cols[0]],0)} "
  f"de los participantes en 2009–2013) y el transporte (hasta el {pc(tc.loc['Transporte, logística y correos',cols[1]],0)} en 2014–2018) pierden peso en 2023–2026. "
  f"Mientras, la educación ({pc(tc.loc['Educación',cols[-1]],0)}), la Administración pública ({pc(tc.loc['Administración pública',cols[-1]],0)}) y la sanidad "
  f"({pc(tc.loc['Sanidad',cols[-1]],0)}) son ya los tres primeros grupos junto al metal. La construcción y el campo, que aún pesaban en 2009–2013 (8 % cada uno), "
  f"prácticamente desaparecen.\n")

# ---------------------------------------------------------------- 2.3 perfil tipo
PT = pd.read_csv(os.path.join(BASE, "series", "22_perfil_tipo_2026.csv"))
JV = pd.read_csv(os.path.join(BASE, "series", "21_ss_jovenes_por_sexo_2018_2026.csv")).set_index("anio")
ptv = lambda r: PT.set_index("rasgo").loc[r]
w("### 2.3. El perfil tipo: qué cumple quien hace huelga\n")
w(fig("g32_perfil_tipo_2026"))
filas = [[r.rasgo, pc(r.pct_huelguistas), pc(r.pct_afiliados) if r.pct_afiliados == r.pct_afiliados else "—",
          n(r.indice_representacion, 2) if r.indice_representacion == r.indice_representacion else "—"] for r in PT.itertuples()]
w("**Tabla 4e. Rasgos de quien hace huelga en 2026 (enero–octubre)**\n")
w(tabla(["Rasgo", "% de huelguistas que lo cumplen", "% de afiliados que lo cumplen", "Índice de representación"], filas))
w("*Fuente: MITES, HUE-SS-R1, R2, SS-5 y SS-6 (octubre de 2026), con huelgas generales. Índice = % entre huelguistas ÷ % entre afiliados "
  "(mayor que 1: grupo sobrerrepresentado). El peso entre afiliados se deduce como jornadas ÷ tasa por 1.000 × 1.000.*\n")
w(f"La persona que más se repite entre quienes hacen huelga en 2026 es **una mujer de 30 a 49 años, de nacionalidad española, con contrato indefinido "
  f"a jornada completa, que trabaja en la educación o la sanidad y para la jornada entera en una huelga de sector**. Cada rasgo lo cumple la mayoría: "
  f"el {pc(ptv('Es mujer').pct_huelguistas,0)} son mujeres, el {pc(ptv('Tiene de 30 a 49 años').pct_huelguistas,0)} tiene de 30 a 49 años, "
  f"el {pc(ptv('Tiene nacionalidad española').pct_huelguistas,0)} es español, el {pc(ptv('Contrato indefinido a jornada completa').pct_huelguistas,0)} "
  f"tiene un indefinido a jornada completa y el {pc(ptv('Trabaja en educación, sanidad o serv. sociales').pct_huelguistas,0)} trabaja en la educación, "
  f"la sanidad o los servicios sociales. El único cruce que se publica es el de sexo por edad: las **mujeres de 30 a 49 años son por sí solas el "
  f"{pc(ptv('Es mujer y tiene de 30 a 49 años').pct_huelguistas,0)}** de todos los huelguistas. La estadística no da el cruce de todos los rasgos a la vez, "
  f"así que no se puede decir cuántos los cumplen todos.\n")
w("El rasgo que más distingue a quien hace huelga del conjunto de los trabajadores no es el sexo ni la edad (índices de 1,25 y 1,26), sino **la actividad**. "
  f"La educación concentra el {pc(ptv('Trabaja en educación').pct_huelguistas,0)} de los huelguistas, pero solo el "
  f"{pc(ptv('Trabaja en educación').pct_afiliados,1)} de los afiliados: está {n(ptv('Trabaja en educación').indice_representacion,1)} veces sobrerrepresentada. "
  "La nacionalidad apenas distingue (índice 1,03).\n")
w(fig("g33_propension_2026"))
w(f"Visto como probabilidad (jornadas de huelga por cada 1.000 afiliados de cada grupo), la educación ({n(399.238,1)}) multiplica por cinco la media "
  f"({n(tas.loc['TOTAL','jornadas_por_1000_afiliados'],1)}). Le siguen la sanidad y los servicios sociales (207,9) y la industria manufacturera (140,6). "
  f"Entre las características personales, las diferencias son menores: el temporal a jornada completa (144,7), los 30–34 años (111,4) y las mujeres (88,0) "
  f"están por encima de la media; los menores de 25 (12,0 entre los de 20 a 24), el tiempo parcial (9,2), los extranjeros (66,5) y los hombres (67,5), por debajo. "
  f"En la hostelería (3,7) y el comercio (11,2) casi no se hace huelga.\n")

# ---------------------------------------------------------------- 2.4 jóvenes por sexo
w("### 2.4. Jóvenes: ¿hacen huelga igual los hombres que las mujeres?\n")
w("Para esta comparación se han descargado además las publicaciones de diciembre de 2022 a 2025 (hue_SS_12_22 a hue_SS_12_25). Son las únicas que publican "
  "el cruce de sexo por edad para esos años; las monografías solo dan totales por sexo. Así la serie queda completa de 2018 (deducido) a 2026. "
  "Se considera joven a quien tiene de 16 a 29 años.\n")
w(fig("g34_jovenes_por_sexo_2018_2026"))
filas = []
for y, r in JV.iterrows():
    filas.append([("2018*" if y == 2018 else ("2026 (ene–oct)" if y == 2026 else y)), n(r.jov_hombres), n(r.jov_mujeres),
                  pc(r.pct_mujeres_jovenes), pc(r.pct_mujeres_16_24), pc(r.pct_mujeres_25_29), pc(r.pct_mujeres_30mas),
                  pc(r.pct_jovenes_entre_hombres), pc(r.pct_jovenes_entre_mujeres),
                  n(r.jorn_por_part_jov_hombres, 2), n(r.jorn_por_part_jov_mujeres, 2), n(r.jorn_por_part_30mas_hombres, 2), n(r.jorn_por_part_30mas_mujeres, 2)])
w("**Tabla 4f. Jóvenes (16–29 años) en huelga, por sexo**\n")
w(tabla(["Año", "Hombres jóvenes", "Mujeres jóvenes", "% mujeres (16–29)", "% mujeres (16–24)", "% mujeres (25–29)", "% mujeres (30 y más)",
         "% jóvenes entre los hombres", "% jóvenes entre las mujeres", "Jorn./part. hombres jóvenes", "Jorn./part. mujeres jóvenes",
         "Jorn./part. hombres 30+", "Jorn./part. mujeres 30+"], filas))
w("*Fuente: MITES, HUE-SS-R1 de diciembre de 2019 a 2025 y de octubre de 2026; *2018 deducido de las variaciones de 2019. Con huelgas generales. "
  "Jorn./part.: jornadas no trabajadas por participante.*\n")
dif = JV.pct_mujeres_jovenes - JV.pct_mujeres_30mas
w(f"Tres diferencias se repiten todos los años:\n")
w(f"1. **Entre los jóvenes que hacen huelga hay todavía más mujeres que entre los mayores.** La diferencia va de {n(dif.min(),1)} a {n(dif.max(),1)} puntos "
  f"según el año ({pc(JV.loc[2026,'pct_mujeres_jovenes'])} frente a {pc(JV.loc[2026,'pct_mujeres_30mas'])} en 2026). Pero esto se debe al tramo de 25 a 29 años "
  f"({pc(JV.loc[2026,'pct_mujeres_25_29'])} de mujeres en 2026). **Entre los de 16 a 24 años el peso femenino es siempre menor** "
  f"({pc(JV.loc[2026,'pct_mujeres_16_24'])} en 2026) y en 2020, 2022 y 2025 los hombres son mayoría ({pc(JV.loc[2025,'pct_mujeres_16_24'])} de mujeres en 2025).")
w(f"2. **Las jóvenes pesan algo más dentro de las mujeres que los jóvenes dentro de los hombres.** En 2026, el {pc(JV.loc[2026,'pct_jovenes_entre_mujeres'])} "
  f"de las mujeres que hacen huelga tiene menos de 30 años, frente al {pc(JV.loc[2026,'pct_jovenes_entre_hombres'])} de los hombres. "
  f"En ambos casos los jóvenes están muy por debajo de su peso entre los afiliados (18 %).")
w(f"3. **Los hombres jóvenes paran más días que las mujeres jóvenes.** Por cada participación pierden de media {n(JV.loc[2026,'jorn_por_part_jov_hombres'],2)} jornadas, "
  f"frente a {n(JV.loc[2026,'jorn_por_part_jov_mujeres'],2)} en 2026. En 2021 y 2022 la diferencia era de más del doble "
  f"({n(JV.loc[2022,'jorn_por_part_jov_hombres'],2)} frente a {n(JV.loc[2022,'jorn_por_part_jov_mujeres'],2)} en 2022). "
  f"Es el mismo patrón que entre los mayores de 30 ({n(JV.loc[2026,'jorn_por_part_30mas_hombres'],2)} frente a {n(JV.loc[2026,'jorn_por_part_30mas_mujeres'],2)}). "
  f"Así que no es algo propio de los jóvenes. Encaja con el peso de los hombres en la industria: en 2026 son el 83 % de sus huelguistas "
  f"y allí cada participación supone 3,8 jornadas, frente a 2,2 en los servicios (HUE-SS-R2). Pero los datos no cruzan sexo, edad y sector a la vez, "
  f"así que no se puede comprobar la causa. Los hombres jóvenes paran algo menos días que los hombres mayores todos los años.\n")
w("La comparación de composición se completa en el apartado 2.5 con tasas: con la afiliación por sexo y edad del banco de series "
  "se puede calcular qué parte de los jóvenes y de las jóvenes afiliados hace huelga (en el tramo de 16 a 24 años, que es como se publica la afiliación).\n")

# ---------------------------------------------------------------- 2.5 tasas
TS = pd.read_csv(os.path.join(BASE, "series", "24_tasas_huelga_2012_2026.csv"))
CAL = pd.read_csv(os.path.join(BASE, "series", "25_calibracion_tasas_2026.csv"))
tv = lambda g, y, v="jornadas_por_1000": TS[(TS.grupo == g) & (TS.anio == y)][v].iloc[0]
w("### 2.5. Tasas de huelga por grupo, 2012–2026\n")
w("Hasta aquí se compara **quién para** (composición). Para saber **qué parte de cada grupo para** hace falta un denominador: las personas "
  "afiliadas de ese grupo. La estadística de huelgas solo publica tasas para 2026. Para el resto de años se ha calculado la tasa con la afiliación "
  "del banco de series del Ministerio (Afiliación de trabajadores al Sistema de la Seguridad Social): afiliados por cuenta ajena "
  "(Régimen General y Minería del Carbón, sistemas especiales Agrario y de Empleados del Hogar y Mar por cuenta ajena), media anual de los datos a último día de mes.\n")
w("**Calibración.** Con este denominador, las tasas de 2026 reproducen las oficiales de la hoja HUE-SS-5 con diferencias inferiores al 0,1 %:\n")
w(tabla(["Grupo", "Tasa calculada", "Tasa oficial (HUE-SS-5)", "Diferencia"],
        [[r.grupo, n(r.tasa_propia, 2), n(r.tasa_oficial, 2), f"{n(r.diferencia_pct, 2)} %"] for r in CAL.itertuples()]))
w("*Jornadas no trabajadas por cada 1.000 afiliados, enero–octubre de 2026.*\n")
w(fig("g35_tasa_total_2012_2026"))
filas = []
for y in range(2012, 2027):
    filas.append([y if y < 2026 else "2026 (ene–oct)", n(tv("Total (ordinarias + generales)", y, "afiliados")),
                  n(tv("Solo huelgas ordinarias", y), 1), n(tv("Total (ordinarias + generales)", y), 1),
                  n(tv("Total (ordinarias + generales)", y, "participantes_por_100"), 2)])
w("**Tabla 4g. Intensidad huelguística en España (Seguridad Social)**\n")
w(tabla(["Año", "Afiliados por cuenta ajena (media)", "Jornadas por 1.000 afiliados (ordinarias)", "Jornadas por 1.000 afiliados (con generales)",
         "Participaciones por 100 afiliados (con generales)"], filas))
w("*Fuente: elaboración propia con HUE-SS-E1, HUE-SS-E3 y el banco de series de afiliación del MITES.*\n")
w(f"Sin las huelgas generales, la intensidad de 2026 ({n(tv('Solo huelgas ordinarias', 2026), 1)} jornadas por 1.000 afiliados) ya supera la de 2012 "
  f"({n(tv('Solo huelgas ordinarias', 2012), 1)}), el año de la reforma laboral. Con las generales, 2012 sigue muy por encima ({n(tv('Total (ordinarias + generales)', 2012), 1)}) "
  f"por el 29-M y el 14-N.\n")
w(fig("g36_jovenes_tasas_por_sexo_2018_2026"))
filas = []
for y in range(2018, 2027):
    f_ = [y if y < 2026 else "2026 (ene–oct)"]
    for g in ("Mujeres, 16-24", "Hombres, 16-24", "Mujeres, 25-54", "Hombres, 25-54", "Mujeres, 55+", "Hombres, 55+"):
        f_.append(n(tv(g, y, "participantes_por_100"), 2))
    for g in ("Mujeres, 16-24", "Hombres, 16-24", "Mujeres, 25-54", "Hombres, 25-54"):
        f_.append(n(tv(g, y), 1))
    filas.append(f_)
w("**Tabla 4h. Tasas de huelga por sexo y edad**\n")
w(tabla(["Año", "Part./100 mujeres 16–24", "Part./100 hombres 16–24", "Part./100 mujeres 25–54", "Part./100 hombres 25–54",
         "Part./100 mujeres 55+", "Part./100 hombres 55+", "Jorn./1.000 mujeres 16–24", "Jorn./1.000 hombres 16–24",
         "Jorn./1.000 mujeres 25–54", "Jorn./1.000 hombres 25–54"], filas))
w("*Fuente: elaboración propia con HUE-SS-R1 (participantes y jornadas por sexo y edad) y la afiliación por sexo y edad del banco de series. "
  "Part./100: participaciones en huelga por cada 100 afiliados del grupo (una persona que para dos veces cuenta dos). 2018 deducido.*\n")
anyos_m = [y for y in range(2018, 2027) if tv("Mujeres, 16-24", y, "participantes_por_100") > tv("Hombres, 16-24", y, "participantes_por_100")]
rj = {y: tv("Ambos sexos, 25-54", y, "participantes_por_100") / tv("Ambos sexos, 16-24", y, "participantes_por_100") for y in range(2018, 2027)}
w(f"**Los menores de 25 hacen mucha menos huelga:** según el año, entre {n(min(rj.values()), 0)} y {n(max(rj.values()), 0)} veces menos que los de 25 a 54 "
  f"(en 2026, {n(tv('Ambos sexos, 16-24', 2026, 'participantes_por_100'), 2)} participaciones por cada 100 afiliados frente a "
  f"{n(tv('Ambos sexos, 25-54', 2026, 'participantes_por_100'), 2)}). **Entre ellos, las chicas paran más a menudo que los chicos** en "
  f"{len(anyos_m)} de los 9 años (en 2026, {n(tv('Mujeres, 16-24', 2026, 'participantes_por_100'), 2)} frente a {n(tv('Hombres, 16-24', 2026, 'participantes_por_100'), 2)}); "
  f"la excepción es {', '.join(str(y) for y in range(2018, 2027) if y not in anyos_m)}. En jornadas, en cambio, la ventaja femenina "
  f"desaparece casi todos los años, porque los chicos que paran lo hacen más días (apartado 2.4). Entre los de 25 a 54 años, la tasa de las mujeres "
  f"supera a la de los hombres en 2026 ({n(tv('Mujeres, 25-54', 2026), 1)} frente a {n(tv('Hombres, 25-54', 2026), 1)} jornadas por 1.000), "
  f"pero no en {', '.join(str(y) for y in range(2018, 2027) if tv('Mujeres, 25-54', y) < tv('Hombres, 25-54', y))}, años en que pesaron más las huelgas del metal y de las finanzas.\n")
w(fig("g37_tasa_actividad_2019_2026"))
TA = pd.read_csv(os.path.join(BASE, "series", "30_tasas_actividad_2019_2026.csv")).set_index("grupo")
TA.columns = [int(c) for c in TA.columns]
w("**Tabla 4i. Jornadas de huelga por cada 1.000 afiliados, por grupo de actividad**\n")
w(tabla(["Grupo de actividad"] + [str(c) if c < 2026 else "2026*" for c in TA.columns],
        [[g] + [n(v, 1) for v in r.values] for g, r in TA.iterrows()]))
w("*Fuente: 2019–2025, elaboración propia (jornadas por división de HUE-SS-3-II y HUE-SS-II; afiliación por división del Régimen General y Minería del Carbón "
  "y del Mar). *2026: tasas oficiales por división de HUE-SS-6, agregadas por grupo. Sin el grupo agrario (la afiliación por división no incluye el "
  "Sistema Especial Agrario).*\n")
lid = {y: TA[y].idxmax() for y in TA.columns}
w(f"Medido así, en proporción a su plantilla, **el metal es el sector más huelguístico** en {sum(1 for v in lid.values() if v == 'Metal y vehículos')} de los 8 años "
  f"({', '.join(str(y) for y, v in lid.items() if v == 'Metal y vehículos')}), con entre {n(min(TA.loc['Metal y vehículos', y] for y, v in lid.items() if v == 'Metal y vehículos'), 0)} y {n(max(TA.loc['Metal y vehículos', y] for y, v in lid.items() if v == 'Metal y vehículos'), 0)} jornadas por 1.000 afiliados esos años. La educación lo encabeza en 2025 "
  f"({n(TA.loc['Educación', 2025], 1)}) y 2026 ({n(TA.loc['Educación', 2026], 1)}), y la sanidad le sigue de cerca esos dos años. Es decir: la educación domina "
  f"el volumen de huelguistas porque es un sector grande y muy movilizado en 2025–2026, pero la propensión del metal a parar es alta de forma sostenida. "
  f"Las finanzas tienen picos aislados (2021 y 2024) y la hostelería y el comercio apenas hacen huelga.\n")

# ---------------------------------------------------------------- 3 sectores
w("## 3. Sectores: de la industria a los servicios públicos\n")
w(fig("g11_industria_servicios_2000_2026"))
w(fig("g13_educacion_sanidad_conflictos_2000_2026"))
SP = pd.read_csv(os.path.join(BASE, "series", "29_conf_actividad_por_periodos.csv"), index_col=0)
nomb_sp = {"industria": "Industria", "servicios": "Servicios", "construccion": "Construcción", "agrario": "Agrario", "educacion": "Educación",
           "sanidad": "Sanidad y servicios sociales", "administracion": "Administración pública", "metal": "Metal y vehículos", "transporte": "Transporte"}
w("**Tabla 5a. Participantes por sector y actividad, por periodos de 1986 a 2026 (conflictos, % de los participantes en huelgas ordinarias)**\n")
w(tabla(["Sector o actividad"] + list(SP.columns), [[nomb_sp[k]] + [pc(v, 1) for v in SP.loc[k].values] for k in nomb_sp]))
w("*Fuente: MITES, banco de series, fichero «Series CNAE-93» (32.xls), acumulados de diciembre (1986–1999; contrastado con las monografías en 2000–2008, "
  "donde coincide exactamente), monografías (2000–2025) y mensual de agosto de 2026. Suma de participantes de cada periodo sobre el total del periodo. "
  "Las actividades son una parte de los sectores (por ejemplo, la educación está dentro de servicios). *2026: enero–agosto.*\n")
w(f"La serie larga confirma el cambio de fondo: la industria reunía el {pc(SP.loc['industria', '1991–1995'], 0)} de los huelguistas en 1991–1995 y "
  f"el {pc(SP.loc['industria', SP.columns[-1]], 0)} en 2021–2026; los servicios pasan del {pc(SP.loc['servicios', '1986–1990'], 0)} al "
  f"{pc(SP.loc['servicios', SP.columns[-1]], 0)}. La construcción, que llegó al {pc(SP.loc['construccion', '1996–2000'], 0)} en 1996–2000, casi desaparece "
  f"desde 2011. La educación multiplica su peso por {n(SP.loc['educacion', SP.columns[-1]] / SP.loc['educacion', '1986–1990'], 1)} desde finales de los ochenta.\n")

# ---------------------------------------------------------------- 3.1 ¿crece el sector o cambia quién hace huelga?
TSP = pd.read_csv(os.path.join(BASE, "series", "32_tasas_sector_periodos.csv"))
DSC = pd.read_csv(os.path.join(BASE, "series", "33_descomposicion_sector.csv")).set_index("periodo")
CSS = pd.read_csv(os.path.join(BASE, "series", "34_tasas_sector_ss_2012_2025.csv")).set_index("periodo")
pv = lambda col: TSP.pivot(index="periodo", columns="sector", values=col).loc[DSC.index]
R_, I_, PA, J_ = pv("part_por_1000"), pv("indice_part"), pv("peso_afiliacion"), pv("jorn_por_1000")
p0, p1 = DSC.index[0], DSC.index[-1]
w("### 3.1. ¿Crece el sector o cambia quién hace huelga?\n")
w("El paso de la huelga a los servicios puede deberse a dos cosas: a que hay muchos más trabajadores en los servicios (efecto empleo) o a que "
  "los trabajadores de los servicios hacen más huelga que antes en comparación con los de la industria (cambio de sujeto). Para separarlas se divide "
  "a los huelguistas de cada sector entre sus afiliados a la Seguridad Social.\n")
w(fig("g41_sector_empleo_barras"))
_S3 = ["industria", "construccion", "servicios"]
_ej = lambda per_: {k: PA.loc[per_, k] / PA.loc[per_, _S3].sum() * 1000 * R_.loc[p0, k] / 1000 for k in _S3}
_a, _b = _ej(p0), _ej(p1)
_ea = {k: PA.loc[p0, k] / PA.loc[p0, _S3].sum() * 1000 for k in _S3}
_eb = {k: PA.loc[p1, k] / PA.loc[p1, _S3].sum() * 1000 for k in _S3}
w("**Cómo se lee y cómo se calcula.** Cada periodo tiene tres barras que suman 100 %. *Empleo* es cómo se reparten los afiliados entre los tres sectores. "
  f"*Esperado* es cómo se repartirían los huelguistas si cada sector siguiera haciendo la huelga de {p0}. *Real* es cómo se reparten de verdad. "
  "Si «Esperado» se parece a «Real», el cambio lo explica el empleo; lo que los separa es lo que ha cambiado quién hace huelga. Un ejemplo con números redondos:\n")
w(f"- **Tasas de {p0}** (participaciones en huelga por cada 1.000 afiliados): industria {n(R_.loc[p0, 'industria'], 0)}, construcción "
  f"{n(R_.loc[p0, 'construccion'], 0)}, servicios {n(R_.loc[p0, 'servicios'], 0)}.\n"
  f"- **Empleo de {p0}**: de cada 1.000 afiliados, {n(_ea['industria'], 0)} son de la industria, {n(_ea['construccion'], 0)} de la construcción y "
  f"{n(_ea['servicios'], 0)} de los servicios. Harían {n(_a['industria'], 0)} + {n(_a['construccion'], 0)} + {n(_a['servicios'], 0)} participaciones: los servicios son "
  f"el {pc(_a['servicios'] / sum(_a.values()) * 100, 0)} de los huelguistas.\n"
  f"- **Empleo de {p1}, con las mismas tasas**: {n(_eb['industria'], 0)}, {n(_eb['construccion'], 0)} y {n(_eb['servicios'], 0)} afiliados; harían "
  f"{n(_b['industria'], 0)} + {n(_b['construccion'], 0)} + {n(_b['servicios'], 0)} participaciones: los servicios serían el {pc(_b['servicios'] / sum(_b.values()) * 100, 0)} "
  f"(barra «Esperado»). En realidad son el {pc(DSC.loc[p1, 'real'], 0)} (barra «Real»).\n")
w("El gráfico siguiente muestra lo mismo con las tasas de cada sector y la evolución de los tres repartos en todos los periodos.\n")
w(fig("g40_sector_tasas_descomposicion"))
filas = []
for per_ in DSC.index:
    filas.append([per_, pc(PA.loc[per_, "industria"]), pc(PA.loc[per_, "servicios"]), pc(PA.loc[per_, "construccion"]),
                  n(R_.loc[per_, "industria"], 1), n(R_.loc[per_, "servicios"], 1), n(R_.loc[per_, "construccion"], 1),
                  n(DSC.loc[per_, "ratio_industria_servicios"], 1), n(I_.loc[per_, "servicios"], 2)])
w("**Tabla 5b. Empleo y tasa de huelga por sector (conflictos, huelgas ordinarias, sin el sector agrario)**\n")
w(tabla(["Periodo", "Industria: % de afiliados", "Servicios: % de afiliados", "Construcción: % de afiliados", "Industria: part./1.000 afiliados",
         "Servicios: part./1.000", "Construcción: part./1.000", "Industria ÷ servicios", "Índice de representación de los servicios"], filas))
w("*Fuente: participantes en huelgas ordinarias (conflictos: banco de series CNAE-93 hasta 1999, monografías 2000–2025) por cada 1.000 afiliados-año del "
  "Régimen General y Minería del Carbón del mismo sector (banco de series de afiliación: hoja AFI-2 por rama CNAE-93, agregada a sectores, hasta 2008; serie por "
  "sector CNAE-2009 desde 2009). En los años de solape (1995–2008) las dos series de afiliación difieren menos de un 2 % en industria y servicios y un 4–5 % en "
  "construcción. Índice de representación: peso entre los huelguistas ÷ peso en la afiliación.*\n")
w("**Tabla 5c. Descomposición del peso de los servicios entre los huelguistas**\n")
w(tabla(["Periodo", "Real", "Si solo cambiara el empleo", "Si solo cambiaran las tasas"],
        [[per_, pc(DSC.loc[per_, "real"]), pc(DSC.loc[per_, "solo_empleo"]), pc(DSC.loc[per_, "solo_tasas"])] for per_ in DSC.index]))
w("*«Si solo cambiara el empleo»: se mantienen las tasas de cada sector de 1986–1990 y se aplica el peso real de cada sector en la afiliación. "
  "«Si solo cambiaran las tasas»: se mantiene el peso de cada sector en la afiliación de 1986–1990 y se aplican las tasas reales.*\n")
sube = DSC.loc[p1, "real"] - DSC.loc[p0, "real"]
emp = DSC.loc[p1, "solo_empleo"] - DSC.loc[p0, "solo_empleo"]
w(f"**A largo plazo, la mayor parte del cambio es efecto empleo.** El peso de los servicios entre los huelguistas sube {n(sube, 0)} puntos, del "
  f"{pc(DSC.loc[p0, 'real'], 0)} en 1986–1990 al {pc(DSC.loc[p1, 'real'], 0)} en 2021–2025. Si cada sector hubiera mantenido su tasa de huelga de 1986–1990, "
  f"el crecimiento del empleo en los servicios los habría llevado igualmente al {pc(DSC.loc[p1, 'solo_empleo'], 0)}: {n(emp, 0)} de los {n(sube, 0)} puntos. "
  f"Si solo hubieran cambiado las tasas, con el empleo de entonces, habrían llegado al {pc(DSC.loc[p1, 'solo_tasas'], 0)}.\n")
w(f"Las tasas de huelga se hunden en los dos grandes sectores casi en la misma proporción: un {n((1 - R_.loc[p1, 'industria'] / R_.loc[p0, 'industria']) * 100, 0)} % "
  f"en la industria y un {n((1 - R_.loc[p1, 'servicios'] / R_.loc[p0, 'servicios']) * 100, 0)} % en los servicios. Por cada afiliado, la industria sigue haciendo "
  f"el doble de huelga que los servicios ({n(DSC.loc[p0, 'ratio_industria_servicios'], 1)} veces en 1986–1990 y {n(DSC.loc[p1, 'ratio_industria_servicios'], 1)} "
  f"en 2021–2025) y, medido en jornadas, la distancia incluso crece (de {n(J_.loc[p0, 'industria'] / J_.loc[p0, 'servicios'], 1)} a "
  f"{n(J_.loc[p1, 'industria'] / J_.loc[p1, 'servicios'], 1)} veces), porque las huelgas industriales son más largas. Lo que sí cambia de verdad es la construcción: "
  f"de {n(R_.loc[p0, 'construccion'], 0)} participaciones por 1.000 afiliados a {n(R_.loc[p1, 'construccion'], 0)}. Su desaparición de la huelga, no el empleo, "
  f"explica buena parte del resto. Aun así, los servicios siguen por debajo de su peso en el empleo (índice {n(I_.loc[p1, 'servicios'], 2)}), aunque cada vez más cerca "
  f"(era {n(I_.loc[p0, 'servicios'], 2)}).\n")
w("**En los últimos años sí hay un cambio de sujeto.** La estadística de conflictos excluye desde 2017 las huelgas de sector estatales, que se concentran en los "
  "servicios (educación, sanidad). La Seguridad Social sí las recoge, y con ella el cuadro de 2012–2025 es distinto:\n")
w(tabla(["Periodo", "Industria: part./1.000 afiliados", "Servicios: part./1.000", "Industria ÷ servicios (participaciones)", "Industria ÷ servicios (jornadas)"],
        [[i, n(r_.part_por_1000_industria, 1), n(r_.part_por_1000_servicios, 1), n(r_.ratio_part_industria_servicios, 2), n(r_.ratio_jorn_industria_servicios, 1)]
         for i, r_ in CSS.iterrows()]))
w("*Fuente: afiliados a la Seguridad Social en huelgas ordinarias por gran sector (HUE-SS-E2, CNAE 2025 reclasificada) entre afiliados del Régimen General y "
  "Minería del Carbón del sector.*\n")
w(f"Los servicios pasan de {n(CSS.iloc[0].part_por_1000_servicios, 1)} a {n(CSS.iloc[-1].part_por_1000_servicios, 1)} participaciones por 1.000 afiliados, mientras la "
  f"industria se mantiene en torno a 20, y la distancia entre ambos se reduce de {n(CSS.iloc[0].ratio_part_industria_servicios, 1)} a "
  f"{n(CSS.iloc[-1].ratio_part_industria_servicios, 2)} veces. Es decir: **el dominio de los servicios en la huelga se explica sobre todo por el peso de su empleo, "
  f"pero en 2021–2025 los trabajadores de los servicios (sobre todo de la educación y la sanidad) paran casi tanto como los de la industria**, algo que no ocurría en 2012–2020. "
  f"En días de huelga, la industria sigue muy por delante.\n")
w("**Límites.** La afiliación no incluye a los funcionarios de Clases Pasivas (buena parte del profesorado y de la Administración que ingresó antes de 2011), pero sus "
  "huelgas sí se cuentan: eso sobrestima la tasa de los servicios, sobre todo antes de 2011, y hace que el cambio de sujeto real sea, si acaso, algo mayor del que "
  "aquí se mide. Se excluye el sector agrario porque sus asalariados estaban fuera del Régimen General hasta 2012.\n")
w(fig("g12_educacion_sanidad_ss_2019_2026"))
sec = d["ss_sector"]
filas = []
for y in range(2000, 2027):
    k = ks.loc[y]
    s_ss = sec.loc[y] if y in sec.index else None
    filas.append([y if y < 2026 else "2026*", pc(k.pct_part_industria), pc(k.pct_part_servicios), pc(k.pct_part_educacion), pc(k.pct_part_sanidad),
                  pc(s_ss.part_industria / s_ss.part_total * 100) if s_ss is not None else "—",
                  pc(s_ss.part_servicios / s_ss.part_total * 100) if s_ss is not None else "—",
                  pc(es_.loc[y, "pct_educacion"]) if y in es_.index else "—", pc(es_.loc[y, "pct_sanidad"]) if y in es_.index else "—"])
w("**Tabla 5. Peso de cada sector en los participantes (%)**\n")
w(tabla(["Año", "Industria (C)", "Servicios (C)", "Educación (C)", "Sanidad y serv. soc. (C)", "Industria (SS)", "Servicios (SS)", "Educación (SS, con generales)", "Sanidad y serv. soc. (SS, con generales)"], filas))
w("*C: conflictos (huelgas ordinarias). SS: Seguridad Social; industria y servicios sobre huelgas ordinarias (HUE-SS-E2, CNAE 2025 reclasificada); "
  "educación (división 85) y sanidad y servicios sociales (86–88) sobre el total con generales. *2026: conflictos hasta agosto y SS hasta octubre.*\n")
w(f"En la estadística de conflictos los servicios pasan del {pc(ks.loc[2000:2009,'pct_part_servicios'].mean(),0)} de los participantes "
  f"en 2000–2009 al {pc(ks.loc[2016:2025,'pct_part_servicios'].mean(),0)} en 2016–2025, y la educación del {pc(ks.loc[2000:2009,'pct_part_educacion'].mean(),0)} "
  f"al {pc(ks.loc[2016:2025,'pct_part_educacion'].mean(),0)}. En la Seguridad Social, la industria cae del 30 % de los participantes en huelgas ordinarias "
  f"en 2012 al {pc(sec.loc[2026,'part_industria']/sec.loc[2026,'part_total']*100,0)} en 2026. Las series son muy volátiles porque un "
  f"solo conflicto grande desplaza todo el reparto (por ejemplo, la educación en 2013 y 2021 o la sanidad en 2023). "
  f"Ojo: desde 2017 la estadística de conflictos no recoge las huelgas de sector estatales. Por eso el pico sanitario de 2025 "
  f"aparece en la Seguridad Social ({pc(es_.loc[2025,'pct_sanidad'],0)} de los participantes en sanidad y servicios sociales) y apenas en conflictos "
  f"({pc(ks.loc[2025,'pct_part_sanidad'],0)}).\n")
w("**Empalme con la CNAE 2025.** En 2026 las secciones cambian de letra (la educación pasa de P a Q y la sanidad de Q a R), "
  "pero las divisiones 85 (educación) y 86–88 (sanidad y servicios sociales) conservan su número. Por eso las series se han empalmado "
  "por división y no por letra. Con la CNAE-93 (2000–2008) se usan las ramas «Educación» y «Actividades sanitarias, veterinarias y "
  "servicios sociales», que son equivalentes en lo esencial.\n")

# ---------------------------------------------------------------- 4 convocantes
w("## 4. Convocantes\n")
w(fig("g15_comites_2000_2025"))
w(fig("g14_convocantes_2000_2025"))
filas = []
for y in [2000, 2005, 2010, 2013] + list(range(2014, 2026)):
    filas.append([y] + [f"{n(conv(o,y),1)} / {n(conv(o,y,'pct_participantes'),1)}" if conv(o, y) == conv(o, y) else "—"
                        for o in ("comites", "CCOO", "UGT", "CGT", "ELA", "CIG", "USO")])
w("**Tabla 6. Convocantes: % de huelgas / % de participantes**\n")
w(tabla(["Año", "Comités", "CCOO", "UGT", "CGT", "ELA", "CIG", "USO"], filas))
w("*Fuente: MITES, cuadro I.7 (2000–2013) y HUE-I.3 (2014–2025). Una huelga puede tener hasta cuatro convocantes. Antes de 2014, CGT y CIG "
  "están dentro de «otros sindicatos»; la fila INTG de 2000–2013 no equivale a la CIG y no se ha usado como tal.*\n")
w(f"El reparto es muy estable: los comités y delegados convocan muchas huelgas pequeñas de empresa. Su peso baja del "
  f"{pc(cv[(cv.convocante=='comites')&(cv.anio.between(2000,2009))].pct_huelgas.mean(),0)} de las huelgas en 2000–2009 al "
  f"{pc(cv[(cv.convocante=='comites')&(cv.anio.between(2016,2025))].pct_huelgas.mean(),0)} en 2016–2025. CCOO y UGT convocan entre el 6 % y el 17 % "
  f"de las huelgas cada una, pero están en las más numerosas (las de sector). CGT ronda el 4–11 % de las huelgas y llega al "
  f"{pc(conv('CGT',2021,'pct_participantes'),0)} de los participantes en 2021. ELA es el caso más llamativo: pasa del {pc(conv('ELA',2014),0)} "
  f"de las huelgas de España en 2014 al {pc(conv('ELA',2022),0)} en 2022, con huelgas largas en el País Vasco, de modo que pesa más en jornadas que en participantes.\n")

# ---------------------------------------------------------------- 5 motivos y ámbito
w("## 5. Motivos, ámbito, duración y resultado\n")
w(fig("g16_motivos_2000_2026"))
w(fig("g17_publico_2000_2026"))
w(fig("g18_empresa_sector_2000_2026"))
w(fig("g19_duracion_2000_2025"))
w(fig("g20_acuerdo_2000_2025"))
filas = []
for y in range(2000, 2027):
    k = kc.loc[y]
    filas.append([y if y < 2026 else "2026*", pc(k.pct_huelgas_negc), pc(k.pct_huelgas_nolab), pc(k.pct_huelgas_publico), pc(k.pct_part_publico),
                  pc(k.pct_huelgas_empresa), pc(k.pct_part_sector), pc(k.pct_d1), pc(k.pct_dnt), pc(k.pct_huelgas_acuerdo), n(k.jornadas_por_participante, 1)])
w("**Tabla 7. Motivos, ámbito, duración y resultado (conflictos, huelgas ordinarias)**\n")
w(tabla(["Año", "Neg. colectiva (% huelgas)", "No laborales (% huelgas)", "Público (% huelgas)", "Público (% part.)", "Empresa (% huelgas)",
         "Sector (% part.)", "1 día (% huelgas)", "No terminadas (%)", "Con acuerdo (% terminadas)", "Jornadas por participante"], filas))
w("*Fuente: MITES, cuadros I.2, I.6, I.8 e I.13 (2000–2013), HUE-I.1, I.2, I.4 e I.6 (2014–2025) y HUE-R1 (2026, hasta agosto; sin duración ni resultado).*\n")
w(f"Desde 2022 la negociación del convenio vuelve a ser el primer motivo, con entre el 43 % y el 54 % de las huelgas. También crecen los motivos no "
  f"estrictamente laborales (14–17 % en 2022–2025, frente al 2–6 % de la década de 2000), sobre todo los de política económica y social. "
  f"Nueve de cada diez huelgas son de empresa, pero las de sector reúnen la mayoría de los participantes "
  f"({pc(kc.loc[2025,'pct_part_sector'],0)} en 2025). El sector público solo convoca una de cada seis huelgas, pero en 2023–2025 "
  f"reunió a más de la mitad de los huelguistas. Las huelgas se alargan: crece la proporción de huelgas que siguen abiertas a 31 de diciembre "
  f"(del 3 % en 2000–2005 al {pc(kc.loc[2025,'pct_dnt'],0)} en 2025). Además, cada vez menos huelgas terminan con acuerdo: "
  f"del 40 % de media en 2000–2009 al {pc(kc.loc[2019:2025,'pct_huelgas_acuerdo'].mean(),0)} en 2019–2025. Parte de esta caída "
  f"se debe al cambio de categorías de 2014.\n")

# ---------------------------------------------------------------- 6 territorio
w("## 6. Territorio\n")
w(fig("g22_ccaa_peso_huelgas"))
w(fig("g21_ccaa_tasa_2026"))
w(fig("g39_tasa_ccaa_2019_2026"))
cca = tr[tr.nivel == "ccaa"].pivot(index="anio", columns="territorio", values="huelgas")
sh = cca.div(cca.sum(axis=1), axis=0) * 100
cct = d["tasas"]; cct = cct[cct.grupo.str.startswith("COMUNIDADES") & cct.categoria.str.isupper()].set_index("categoria")
mapa = {"Andalucía": "ANDALUCÍA", "Aragón": "ARAGÓN", "Asturias": "ASTURIAS (PRINCIPADO DE)", "Baleares": "BALEARS (ILLES)",
        "Canarias": "CANARIAS", "Cantabria": "CANTABRIA", "Castilla-La Mancha": "CASTILLA-LA MANCHA", "Castilla y León": "CASTILLA Y LEÓN",
        "Cataluña": "CATALUÑA", "C. Valenciana": "COMUNITAT VALENCIANA", "Extremadura": "EXTREMADURA", "Galicia": "GALICIA",
        "Madrid": "MADRID (COMUNIDAD DE)", "Murcia": "MURCIA (REGIÓN DE)", "Navarra": "NAVARRA (C. FORAL DE)", "País Vasco": "PAÍS VASCO",
        "La Rioja": "RIOJA (LA)", "Ceuta": "CEUTA", "Melilla": "MELILLA"}
filas = []
for c in sh.loc[2016:2025].mean().sort_values(ascending=False).index:
    k = mapa.get(c)
    filas.append([c, pc(sh.loc[2000:2009, c].mean()), pc(sh.loc[2016:2025, c].mean()), n(cca.loc[2025, c]),
                  n(cct.loc[k, "jornadas_por_1000_afiliados"], 1) if k in cct.index else "—"])
w("**Tabla 8. Comunidades autónomas**\n")
w(tabla(["Comunidad", "% de huelgas 2000–2009 (C)", "% de huelgas 2016–2025 (C)", "Huelgas 2025 (C)", "Jornadas por 1.000 afiliados, 2026 (SS)"], filas))
w("*C: conflictos, por repercusión territorial (una huelga que afecta a varias comunidades cuenta en cada una). SS: HUE-SS-5, enero–octubre de 2026, con huelgas generales.*\n")
w("El País Vasco es el territorio más huelguístico con mucha diferencia: más de una de cada cuatro huelgas de España (27,7 % en 2016–2025) y "
  "221 jornadas por 1.000 afiliados en 2026, casi el triple de la media. La Comunitat Valenciana es la tercera comunidad por intensidad en 2026 "
  "(130,6), tras Galicia. Sus tres provincias están por encima de la media.\n")

# ---------------------------------------------------------------- Castellón
w("### La provincia de Castellón\n")
w(fig("g23_castellon_huelgas_2000_2026"))
w(fig("g24_castellon_jornadas_2000_2026"))
w(fig("g25_castellon_ss_2022_2026"))
w(fig("g38_castellon_tasa_2019_2026"))
w(fig("g26_provincias_tasa_2026"))
cs = tr[tr.territorio == "Castellón"].set_index("anio")
cs2 = st[st.territorio == "Castellón"].set_index("anio")
filas = []
for y in cs.index:
    filas.append([y if y < 2026 else "2026*", n(cs.loc[y, "huelgas"]), n(cs.loc[y, "participantes"]), n(cs.loc[y, "jornadas"]),
                  n(cs2.loc[y, "participantes"]) if y in cs2.index else "—", n(cs2.loc[y, "jornadas"]) if y in cs2.index else "—"])
w("**Tabla 9. Castellón: serie completa**\n")
w(tabla(["Año", "Huelgas (C)", "Participantes (C)", "Jornadas (C)", "Participantes (SS)", "Jornadas (SS)"], filas))
w("*C: conflictos con repercusión en la provincia (II.1 y su continuación en 2000–2013; HUE-III.1 en 2014–2025; HUE-3 en 2026, hasta agosto). "
  "SS: provincia de cotización (HUE-SS-III en 2022–2025; HUE-SS-4 en 2026, hasta octubre). La serie provincial de la SS empieza en 2022. "
  "*2026 provisional.*\n")
w(f"En la estadística de conflictos, Castellón pasa de 18 huelgas anuales de media en 2000–2009 a 9 en 2014–2025. Los años 2000–2002 "
  f"(con la huelga general del 20-J en 2002: 34.802 participantes) no tienen comparación posterior. Desde 2014 la provincia se mueve entre "
  f"85 y 3.551 jornadas al año. En la Seguridad Social el salto es reciente: de 560–582 jornadas en 2022–2023 a 6.942 en 2024 y "
  f"**{n(cs2.loc[2026,'jornadas'])} en enero–octubre de 2026**, con {n(cs2.loc[2026,'participantes'])} participantes. Eso supone "
  f"{n(tas.loc['Castellón','jornadas_por_1000_afiliados'],1)} jornadas por cada 1.000 afiliados, la tercera provincia de España tras Álava "
  f"({n(tas.loc['Araba/Álava','jornadas_por_1000_afiliados'],1)}) y Gipuzkoa ({n(tas.loc['Guipúzcoa','jornadas_por_1000_afiliados'],1)}). "
  f"El grueso llega en junio de 2026: el acumulado pasa de 3.306 jornadas hasta mayo a 33.153 hasta junio. "
  f"La diferencia entre las dos fuentes en 2026 (143 jornadas en conflictos hasta agosto frente a 41.999 en la Seguridad Social) "
  f"apunta a huelgas de ámbito autonómico o estatal que la estadística de conflictos no imputa a la provincia o no recoge. "
  f"Los datos publicados no permiten identificar de qué huelga se trata.\n")

# ---------------------------------------------------------------- 7 conclusiones
w("## 7. Conclusiones\n")
w("1. **La huelga cambia de forma más que de volumen.** Hay menos huelgas que en los ochenta y noventa, pero desde 2021 vuelven a crecer "
  "las jornadas perdidas en huelgas ordinarias, y 2026 marca el máximo de la serie de la Seguridad Social.")
w("2. **Quien hace huelga hoy es sobre todo una trabajadora de la educación o de la sanidad, de 30 a 49 años y con contrato indefinido.** "
  "Las mujeres están 12 puntos por encima de su peso entre los afiliados y los temporales a jornada completa casi doblan el suyo. "
  "Los jóvenes, los extranjeros y los contratos a tiempo parcial están infrarrepresentados.")
w("3. **Del taller al servicio público.** La industria ha perdido protagonismo frente a los servicios, y dentro de ellos frente a la educación y la sanidad, "
  "con más huelgas de sector y en el sector público.")
w("4. **Dos lógicas de convocatoria.** Los comités convocan la mayoría de las huelgas (pequeñas, de empresa) y CCOO y UGT, las más numerosas (de sector). "
  "ELA se ha convertido en un actor de primer orden en número de huelgas, y CGT tiene picos de movilización.")
w("5. **Más conflicto por convenio, más largo y con menos acuerdos.**")
w("6. **El mapa sigue siendo vasco**, con Galicia y la Comunitat Valenciana por encima de la media en 2026. **Castellón** es en 2026 la tercera "
  "provincia más huelguística de España según la Seguridad Social, un salto muy reciente frente a su trayectoria de baja conflictividad.\n")

# ---------------------------------------------------------------- limitaciones
w("## Limitaciones metodológicas\n")
w("- **Las dos fuentes no cuadran.** La estadística de conflictos (autoridades laborales) y la de afiliados en huelga (Seguridad Social) "
  "miden cosas distintas y con coberturas distintas. Por ejemplo, en 2025 dan 329.636 y 340.879 participantes en huelgas ordinarias, y en 2013, "
  "432.074 y 178.831. No se suman ni se comparan entre sí. El gráfico 5 lo ilustra.")
w("- **Huelgas generales en conflictos.** Se incluyen en 2000–2013 como categoría aparte (y se han separado para calcular los porcentajes), "
  "excepto el 29-S de 2010, el 29-M y el 14-N de 2012 y algunas huelgas educativas estatales. Desde 2017 se excluyen también las huelgas de sector "
  "de ámbito nacional, lo que infravalora las grandes huelgas estatales de la educación y la sanidad.")
w("- **Participantes ≠ personas.** Quien participa en varias huelgas cuenta varias veces.")
w("- **Saltos de serie.** Hay un cambio de cuestionario en 2014 (resultado, motivos y convocantes). Las clasificaciones de actividad cambian: "
  "CNAE-93 (2000–2008), CNAE-2009 (2009–2025) y CNAE 2025 (2026). El empalme se hace por división (85 y 86–88). CGT y CIG solo "
  "aparecen separadas desde 2014.")
w("- **Revisiones.** Las cifras se revisan en cada publicación. Aquí se usa siempre la versión más reciente: para la Seguridad Social, el fichero "
  "de octubre de 2026 (por ejemplo, 2024 = 536.146 jornadas; la monografía de 2025 daba 536.144). El banco de series de 1982–2025 no está "
  "actualizado para 2023–2024 (da 657 huelgas en 2024 frente a las 707 de las monografías), por lo que solo se usa para 1982–1999. "
  "En su fichero CNAE-93, la fila de diciembre de 2005 de la hoja de ramas está etiquetada como 2006; se ha corregido.")
w("- **Hitos.** Las normas marcadas en los gráficos son una referencia temporal verificada en el BOE, no una explicación causal.")
w("- **2026 es provisional y parcial:** conflictos hasta agosto (sin convocantes, duración ni resultado) y Seguridad Social hasta octubre.")
w("- **Tasas y peso entre afiliados.** El peso de cada grupo entre los afiliados en 2026 se deduce de las tasas oficiales (jornadas ÷ tasa × 1.000). "
  "Para 2012–2025 las tasas se calculan con la afiliación del banco de series (media de datos a último día de mes); en 2026 reproducen las oficiales "
  "con diferencias inferiores al 0,1 %. La afiliación por edad solo existe en tramos de 16–19, 20–24, 25–54 y 55 y más, y la de actividad no incluye "
  "los sistemas especiales Agrario y de Hogar. "
  "La columna TOTAL de la hoja HUE-SS-8 tiene enero y febrero intercambiados respecto a HUE-SS-7 y no se ha usado.")
w("- **Cifras de referencia.** Todas las cifras de control facilitadas cuadran con los ficheros, salvo una diferencia de redondeo: "
  "ELA convoca el 12,35 % de las huelgas de 2025 (12,3 %, no 12,4 %).")
w("- **Datos anteriores a 1982:** no existen en formato descargable en la web del Ministerio.\n")
w("## Reproducibilidad\n")
w("Los scripts están en `huelgas/scripts/`: `descargar.sh`, `inventario.py`, `extraer.py`, `extraer_perfil.py`, `extraer_sexo.py`, `extraer_cnae93.py`, `tasas.py`, `validar.py`, `indicadores.py`, `graficos.py` (con `graficos_perfil.py`, `graficos_sexo.py` y `graficos_periodos.py`), "
  "`informe.py` y `presentacion.py`. Los ficheros originales están en `huelgas/datos/` y las series en CSV, en `huelgas/series/` (con `inventario.md`).\n")

open(os.path.join(BASE, "informe", "informe-huelgas.md"), "w").write("\n".join(M))
print("ok", sum(len(x) for x in M), "caracteres")
