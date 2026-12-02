/* Web «¿Quién hace huelga en España? 1982–2026» · @poloi
   Cada sección tiene un estado (las opciones pulsadas) y una función que dibuja el gráfico y devuelve
   el titular, las cifras destacadas, la leyenda y la fuente. Todas las cifras salen de data/huelgas.json. */
(async function () {
  const D = await fetch("data/huelgas.json").then(r => r.json());
  const { C, fmt, pct } = G;
  const R = {}, estado = {}, svgs = {};
  const fr = (a, b) => a / b;   // utilidad
  const ult = a => a[a.length - 1];
  const media = a => a.reduce((x, y) => x + y, 0) / a.length;
  const sumaIdx = (arr, anios, a, b) => arr.filter((_, i) => anios[i] >= a && anios[i] <= b);

  // hitos del BOE (fecha -> año decimal)
  const HITOS = D.hitos.filter(h => h.boe_id !== "BOE-A-2012-9364").map(h => {
    const [y, m, d] = h.fecha.split("-").map(Number);
    const corto = { "1994": "Reforma laboral 1994", "2002": "RDL 5/2002", "2010": "Reforma laboral 2010", "2012": "Reforma laboral 2012",
      "2020": "Estado de alarma", "2021": "Reforma laboral 2021" }[String(y)];
    return { x: y + (m - 1) / 12 + d / 365, t: corto };
  });

  const FUENTE_C = "Fuente: MITES, Estadística de Huelgas y Cierres Patronales (conflictos desarrollados).";
  const FUENTE_S = "Fuente: MITES, Estadística de Huelgas y Cierres Patronales (afiliados a la Seguridad Social en huelga).";
  const FUENTE_AFI = " Denominador: afiliados por cuenta ajena (banco de series del MITES), media de datos a último día de mes.";

  // ---------------------------------------------------------------- 1. evolución larga
  R.evolucion = (st, g) => {
    const L = D.larga, x = L.anio, n = x.length;
    const m = st.metrica;
    const div = m === "huelgas" ? 1 : 1e6;
    const ordi = L[m].map((v, i) => (v - (L[m + "_gen"][i] || 0)) / div);
    const gen = L[m + "_gen"].map(v => (v || 0) / div);
    const f = m === "huelgas" ? (v => fmt(v)) : (v => fmt(v, 1));
    const svg = G.barras(g, {
      categorias: x, apiladas: true, f, unidad: m === "huelgas" ? "Huelgas desarrolladas" : (m === "jornadas" ? "Millones de jornadas no trabajadas" : "Millones de participantes"),
      series: [{ nombre: "Huelgas ordinarias", valores: ordi, color: C.negro, colorResalte: C.gris }, { nombre: "Huelgas generales", valores: gen, color: C.rojo }],
      resaltar: [n - 1], hitos: st.hitos === "si" ? HITOS : [], alto: 400,
      notaTip: i => (x[i] < 1986 ? "<br><small>Hasta 1985 no se separan las huelgas generales</small>" : "") +
        (x[i] === 2026 ? "<br><small>2026: enero–agosto, provisional</small>" : "") +
        (x[i] >= 2017 ? "<br><small>Desde 2017 se excluyen generales y huelgas de sector estatales</small>" : "") });
    const tit = {
      jornadas: "Los grandes picos los marcan las huelgas generales; desde 2005 ningún año llega a 1,6 millones de jornadas",
      huelgas: `Se convocan menos huelgas: más de 1.000 al año hasta 1993 y entre ${fmt(Math.min(...sumaIdx(L.huelgas, x, 2014, 2025)))} y ${fmt(Math.max(...sumaIdx(L.huelgas, x, 2014, 2025)))} desde 2014`,
      participantes: "Las huelgas generales de 1988, 1992, 1994 y 2002 movilizaron cada una entre 3,8 y 5 millones de participantes"
    }[m];
    const iMax = L.jornadas.indexOf(Math.max(...L.jornadas));
    return { svg, titulo: tit,
      figs: [{ n: fmt(L.jornadas[iMax] / 1e6, 1) + " M", t: `jornadas perdidas en ${x[iMax]}, el máximo de la serie (14-D)` },
             { n: fmt(L.huelgas[x.indexOf(2025)]), t: "huelgas en 2025, frente a 1.551 en 1991" },
             { n: fmt(L.huelgas[n - 1]), t: "huelgas entre enero y agosto de 2026", c: C.rojo }],
      leyenda: [{ nombre: "Huelgas ordinarias", color: C.negro }, { nombre: "Huelgas generales", color: C.rojo }, { nombre: "2026 (enero–agosto)", color: C.gris }],
      fuente: FUENTE_C + " Banco de series (1982–1999), monografías anuales (2000–2025) y mensual de agosto de 2026. Las líneas punteadas marcan la fecha de normas en el BOE (referencia temporal, no causa)." };
  };

  // ---------------------------------------------------------------- 2. Seguridad Social
  R.seguridad = (st, g) => {
    const S = D.ss, x = S.anio, n = x.length, m = st.metrica;
    let ordi, gen, f, unidad, tit;
    if (m === "participantes") {
      ordi = S.part_total; gen = S.gen_part; f = v => fmt(v / 1000) + " mil"; unidad = "Participantes";
      tit = `En diez meses, las huelgas ordinarias de 2026 ya suman ${fmt(ult(S.part_total))} participantes, el máximo desde 2012`;
    } else if (m === "jornadas") {
      ordi = S.jorn_total; gen = S.gen_jorn; f = v => fmt(v / 1000) + " mil"; unidad = "Jornadas no trabajadas";
      tit = `Entre enero y octubre, 2026 ya supera en un ${fmt((ult(S.jorn_total) / S.jorn_total[0] - 1) * 100)} % las jornadas de huelga ordinaria de 2012, el anterior máximo`;
    } else {
      ordi = S.tasa_ordinarias; gen = S.tasa_total.map((v, i) => v - S.tasa_ordinarias[i]); f = v => fmt(v, 1); unidad = "Jornadas por cada 1.000 afiliados";
      tit = `Sin contar las huelgas generales, la intensidad huelguística de 2026 (${fmt(ult(S.tasa_ordinarias), 1)} jornadas por 1.000 afiliados) ya supera la de 2012 (${fmt(S.tasa_ordinarias[0], 1)})`;
    }
    const svg = G.barras(g, { categorias: x, apiladas: true, f, unidad, etiquetas: "total", alto: 380, resaltar: [n - 1],
      hitos: st.hitos === "si" ? HITOS : [],
      series: [{ nombre: "Huelgas ordinarias", valores: ordi, color: C.negro, colorResalte: C.rojo }, { nombre: "Huelgas generales", valores: gen, color: C.grisc }],
      notaTip: i => { const gs = D.generales.filter(z => z.anio === x[i]).map(z => z.convocatoria.replace("Conv ", "")); return gs.length ? `<br><small>Generales: ${gs.join(", ")}</small>` : ""; } });
    return { svg, titulo: tit,
      figs: [{ n: fmt(ult(S.jorn_total)), t: "jornadas de huelga ordinaria en enero–octubre de 2026", c: C.rojo },
             { n: fmt(ult(S.tasa_total), 1), t: "jornadas por cada 1.000 afiliados en 2026 (con generales)" },
             { n: fmt(S.gen_part[0]), t: "participantes en las huelgas generales de 2012 (29-M y 14-N)" }],
      leyenda: [{ nombre: "Huelgas ordinarias", color: C.negro }, { nombre: "Huelgas generales", color: C.grisc }, { nombre: "2026 (enero–octubre, ordinarias)", color: C.rojo }],
      fuente: FUENTE_S + " HUE-SS-E1 y E3 (octubre de 2026)." + (m === "tasa" ? FUENTE_AFI : "") };
  };

  // ---------------------------------------------------------------- 3. perfil tipo
  const T26 = Object.fromEntries(D.tasas2026.map(r => [r.categoria, r]));
  R.perfil = (st, g) => {
    if (st.vista === "rasgos") {
      const P = D.perfil_tipo;
      const svg = G.hbarras(g, { etiquetas: P.map(r => r.rasgo), f: v => pct(v, 1), fEje: v => pct(v, 0), max: 100, margenIzq: 330,
        series: [{ nombre: "Huelguistas 2026", valores: P.map(r => r.pct_huelguistas), color: C.rojo },
                 { nombre: "Afiliados 2026", valores: P.map(r => r.pct_afiliados), color: C.gris }] });
      const ed = P.find(r => r.rasgo === "Trabaja en educación");
      return { svg, titulo: "Perfil tipo en 2026: mujer, de 30 a 49 años, española, con contrato indefinido a jornada completa y de la educación o la sanidad",
        figs: [{ n: pct(P[0].pct_huelguistas, 1), t: `son mujeres (${pct(P[0].pct_afiliados, 1)} entre los afiliados)`, c: C.rojo },
               { n: pct(P.find(r => r.rasgo.startsWith("Es mujer y")).pct_huelguistas, 0), t: "son mujeres de 30 a 49 años" },
               { n: fmt(ed.indice_representacion, 1) + " veces", t: "está sobrerrepresentada la educación respecto a su peso en la afiliación" }],
        leyenda: [{ nombre: "Huelguistas (enero–octubre de 2026)", color: C.rojo }, { nombre: "Personas afiliadas", color: C.gris }],
        fuente: FUENTE_S + " HUE-SS-R1, R2, SS-5 y SS-6, con huelgas generales. Peso entre afiliados = jornadas ÷ tasa por 1.000 × 1.000. Cada barra es un rasgo por separado: la estadística no publica el cruce de todos a la vez." };
    }
    const act = Object.fromEntries(D.actividad_tasa.map(r => [r.grupo, r["2026"]]));
    const items = [["Actividad: educación", act["Educación"]], ["Actividad: sanidad", act["Sanidad"]], ["Actividad: metal y vehículos", act["Metal y vehículos"]],
      ["Actividad: transporte", act["Transporte, logística y correos"]], ["Actividad: Administración pública", act["Administración pública"]],
      ["Actividad: comercio", act["Comercio"]], ["Actividad: hostelería", act["Hostelería"]],
      ["Contrato temporal, jornada completa", T26["Temporal Tiempo Completo"].jornadas_por_1000_afiliados],
      ["Contrato indefinido, jornada completa", T26["Indefinido Tiempo Completo"].jornadas_por_1000_afiliados],
      ["Contrato indefinido, parcial", T26["Indefinido Tiempo Parcial"].jornadas_por_1000_afiliados],
      ["30 a 34 años", T26["DE 30 A 34 AÑOS"].jornadas_por_1000_afiliados], ["20 a 24 años", T26["DE 20 A 24 AÑOS"].jornadas_por_1000_afiliados],
      ["Mujeres", T26["Mujeres"].jornadas_por_1000_afiliados], ["Hombres", T26["Hombres"].jornadas_por_1000_afiliados],
      ["Españoles", T26["Españoles"].jornadas_por_1000_afiliados], ["Extranjeros", T26["Extranjeros"].jornadas_por_1000_afiliados]];
    const med = T26["TOTAL"].jornadas_por_1000_afiliados;
    const svg = G.hbarras(g, { etiquetas: items.map(i => i[0]), f: v => fmt(v, 1), fEje: v => fmt(v), margenIzq: 280, ref: { v: med, t: `Media: ${fmt(med, 1)}` },
      colores: items.map(i => i[1] > med ? C.rojo : C.gris), series: [{ nombre: "Jornadas por 1.000 afiliados", valores: items.map(i => i[1]), color: C.rojo }] });
    return { svg, titulo: `Lo que más predice la huelga es dónde se trabaja: la educación pierde ${fmt(act["Educación"], 0)} jornadas por cada 1.000 afiliados, ${fmt(act["Educación"] / med, 0)} veces la media`,
      figs: [{ n: fmt(act["Educación"], 1), t: "jornadas por 1.000 afiliados en educación", c: C.rojo }, { n: fmt(med, 1), t: "media de España" },
             { n: fmt(act["Hostelería"], 1), t: "en hostelería, donde casi no se hace huelga" }],
      leyenda: [{ nombre: "Por encima de la media", color: C.rojo }, { nombre: "Por debajo de la media", color: C.gris }],
      fuente: FUENTE_S + " HUE-SS-5 y HUE-SS-6 (tasas oficiales, enero–octubre de 2026, con huelgas generales). Actividad: grupos de divisiones CNAE 2025." };
  };

  // ---------------------------------------------------------------- 4. retrato año a año
  const MID = [17.5, 22, 27, 32, 37, 42, 47, 52, 57, 62, 67];
  const edadesAf = D.tasas2026.filter(r => r.grupo === "EDAD").map(r => r.pct_entre_afiliados);
  const edadMediaAf = edadesAf.reduce((a, v, i) => a + v * MID[i], 0) / edadesAf.reduce((a, v) => a + v, 0);
  const IND = {
    mujeres: { nom: "% de mujeres", ref: T26["Mujeres"].pct_entre_afiliados, f: v => pct(v, 1) },
    edad_media: { nom: "Edad media (años)", ref: edadMediaAf, f: v => fmt(v, 1), min: 38 },
    menos30: { nom: "% de menores de 30 años", ref: edadesAf.slice(0, 3).reduce((a, b) => a + b, 0), f: v => pct(v, 1) },
    extranjeros: { nom: "% de extranjeros", ref: T26["Extranjeros"].pct_entre_afiliados, f: v => pct(v, 1) },
    indef_completa: { nom: "% con indefinido a jornada completa", ref: T26["Indefinido Tiempo Completo"].pct_entre_afiliados, f: v => pct(v, 1) },
    temp_completa: { nom: "% con temporal a jornada completa", ref: T26["Temporal Tiempo Completo"].pct_entre_afiliados, f: v => pct(v, 1) },
    educ_sanidad: { nom: "% de educación, sanidad y servicios sociales", ref: 17.73, f: v => pct(v, 1) }
  };
  R.retrato = (st, g) => {
    const P = D.perfil, k = st.indicador, I = IND[k];
    const v = P[k];
    const svg = G.lineas(g, { x: P.anio, series: [{ nombre: "Huelguistas", valores: v, color: C.rojo }], f: I.f, min: I.min ?? 0,
      referencias: [{ v: I.ref, t: `Personas afiliadas en 2026: ${I.f(I.ref)}` }], alto: 340, xEtiqueta: a => a === 2018 ? "2018*" : a });
    const vals = v.filter(z => z != null);
    const tit = {
      mujeres: `Las mujeres son mayoría todos los años: del ${pct(Math.min(...vals), 0)} al ${pct(Math.max(...vals), 0)} de quienes hacen huelga, frente al ${pct(I.ref, 0)} de los afiliados`,
      edad_media: `La edad media de quien hace huelga oscila entre ${fmt(Math.min(...vals), 1)} y ${fmt(Math.max(...vals), 1)} años, muy cerca de la de los afiliados (${fmt(I.ref, 1)})`,
      menos30: `Los menores de 30 nunca pasan del ${pct(Math.ceil(Math.max(...vals)), 0)} de los huelguistas, cuando son el ${pct(I.ref, 0)} de los afiliados`,
      extranjeros: `Uno de cada ocho huelguistas es extranjero todos los años (${pct(ult(vals), 1)} en 2026), algo menos que su peso en la afiliación`,
      indef_completa: `Entre el ${pct(Math.min(...vals), 0)} y el ${pct(Math.max(...vals), 0)} de quienes hacen huelga tienen un indefinido a jornada completa`,
      temp_completa: `El temporal a jornada completa pesa entre el ${pct(Math.min(...vals), 0)} y el ${pct(Math.max(...vals), 0)} de los huelguistas, más que entre los afiliados (${pct(I.ref, 1)})`,
      educ_sanidad: `Educación, sanidad y servicios sociales pasan del ${pct(vals[0], 0)} de los huelguistas en 2019 al ${pct(ult(vals), 0)} en 2026`
    }[k];
    return { svg, titulo: tit, figs: [],
      leyenda: [{ nombre: "Quienes hacen huelga", color: C.rojo, linea: true }, { nombre: "Personas afiliadas, 2026", color: C.negro, disc: true }],
      fuente: FUENTE_S + " Con huelgas generales. *2018 deducido de las variaciones interanuales publicadas en diciembre de 2019 (sin datos de actividad). 2026: enero–octubre. Edad media estimada con el punto medio de cada tramo de cinco años." };
  };

  // ---------------------------------------------------------------- 5. jóvenes, mujeres y hombres
  R.jovenes = (st, g) => {
    const e = st.edad, med = st.medida;
    const M = D.sexo_edad[`Mujeres, ${e}`], H = D.sexo_edad[`Hombres, ${e}`];
    const mm = M[med], hh = H[med];
    const f = med === "part100" ? (v => fmt(v, 2)) : (v => fmt(v, 1));
    const svg = G.lineas(g, { x: M.anio, f, alto: 340, xEtiqueta: a => a === 2018 ? "2018*" : a,
      series: [{ nombre: "Mujeres", valores: mm, color: C.rojo }, { nombre: "Hombres", valores: hh, color: C.negro }],
      unidad: med === "part100" ? "Participaciones por cada 100 afiliados" : "Jornadas por cada 1.000 afiliados" });
    const nM = mm.filter((v, i) => v > hh[i]).length, N = mm.length;
    const etE = e === "todas las edades" ? "de todas las edades" : `de ${e.replace("-", " a ").replace("+", " y más")} años`;
    const tit = med === "part100"
      ? `Las mujeres ${etE} participan en más huelgas que los hombres en ${nM} de los ${N} años`
      : `Las mujeres ${etE} pierden más jornadas de huelga que los hombres en ${nM} de los ${N} años`;
    const j = D.sexo_edad["Ambos sexos, 16-24"].part100, a = D.sexo_edad["Ambos sexos, 25-54"].part100;
    const ratios = j.map((v, i) => a[i] / v);
    return { svg, titulo: tit,
      figs: [{ n: fmt(ult(mm), med === "part100" ? 2 : 1), t: `mujeres ${etE} en 2026`, c: C.rojo }, { n: fmt(ult(hh), med === "part100" ? 2 : 1), t: `hombres ${etE} en 2026` },
             { n: `${fmt(Math.min(...ratios), 0)}–${fmt(Math.max(...ratios), 0)} veces`, t: "menos huelga hacen los de 16–24 que los de 25–54, según el año" }],
      leyenda: [{ nombre: "Mujeres", color: C.rojo, linea: true }, { nombre: "Hombres", color: C.negro, linea: true }],
      fuente: FUENTE_S + " HUE-SS-R1 por sexo y edad (diciembre de 2019–2025 y octubre de 2026; *2018 deducido), con huelgas generales." + FUENTE_AFI + " La afiliación por edad solo existe en tramos 16–24, 25–54 y 55 y más. Participaciones: quien para en dos huelgas cuenta dos veces." };
  };

  // ---------------------------------------------------------------- 6. en qué trabaja
  R.actividad = (st, g) => {
    const comp = st.vista === "composicion";
    const src = comp ? D.actividad_ss : D.actividad_tasa;
    const cols = Object.keys(src[0]).filter(k => k !== "grupo").sort();
    const filas = [...src].sort((a, b) => (b["2026"] ?? 0) - (a["2026"] ?? 0));
    const svg = G.calor(g, { filas: filas.map(r => r.grupo), columnas: cols.map(c => c === "2026" ? "2026*" : c),
      valores: filas.map(r => cols.map(c => r[c])), vmax: comp ? 45 : 200, f: v => comp ? fmt(v, 0) : fmt(v, 0) });
    const t = D.actividad_tasa, met = t.find(r => r.grupo === "Metal y vehículos");
    const lideres = cols.filter(c => t.reduce((b, r) => (r[c] ?? -1) > (b[c] ?? -1) ? r : b)["grupo"] === "Metal y vehículos");
    const tit = comp
      ? `Educación, sanidad y servicios sociales pasan del ${pct(D.perfil.educ_sanidad[1], 0)} de los huelguistas en 2019 al ${pct(ult(D.perfil.educ_sanidad), 0)} en 2026`
      : `En proporción a su plantilla, el metal es el sector más huelguístico en ${lideres.length} de los ${cols.length} años; la educación encabeza 2025 y 2026`;
    return { svg, titulo: tit, figs: [],
      leyenda: [{ nombre: comp ? "% de quienes hacen huelga (más oscuro = más peso; satura en 45 %)" : "Jornadas por 1.000 afiliados (satura en 200)", color: C.rojo }],
      fuente: FUENTE_S + (comp ? " % de participantes (con generales) por grupo de divisiones de actividad: HUE-SS-3-I (dic. 2019–2021), HUE-SS-II (2022–2025), HUE-SS-3 (oct. 2026)."
        : " 2019–2025: jornadas por división y afiliación por división del Régimen General y Minería del Carbón y del Mar (banco de series). 2026: tasas oficiales de HUE-SS-6 agregadas por grupo.") +
        " La estadística no recoge la ocupación: la actividad de la empresa es la mejor aproximación a la profesión. *2026: enero–octubre." };
  };

  // ---------------------------------------------------------------- 7. sectores desde 1986
  const NOMS = { industria: "Industria", servicios: "Servicios", construccion: "Construcción", agrario: "Agrario", educacion: "Educación",
    sanidad: "Sanidad y servicios sociales", administracion: "Administración pública", metal: "Metal y vehículos", transporte: "Transporte" };
  R.sectores = (st, g) => {
    const P = Object.fromEntries(D.periodos_1986.map(r => [r.clave, r]));
    const per = Object.keys(D.periodos_1986[0]).filter(k => k !== "clave");
    let svg, tit;
    const SE = D.sector_empleo, perE = SE.descomposicion.map(r => r.periodo);
    if (st.vista === "tasas") {
      const tv = (sec) => perE.map(p => SE.tasas.find(r => r.periodo === p && r.sector === sec).part_por_1000);
      svg = G.barras(g, { categorias: perE, f: v => fmt(v, 0), etiquetas: "total", alto: 380, unidad: "Participaciones en huelga por cada 1.000 afiliados",
        series: [{ nombre: "Industria", valores: tv("industria"), color: C.negro }, { nombre: "Servicios", valores: tv("servicios"), color: C.rojo },
                 { nombre: "Construcción", valores: tv("construccion"), color: C.gris }] });
      const d0 = SE.descomposicion[0], d1 = ult(SE.descomposicion);
      return { svg, titulo: `Por cada afiliado, la industria sigue haciendo el doble de huelga que los servicios (${fmt(d0.ratio_industria_servicios, 1)} veces en 1986–1990, ${fmt(d1.ratio_industria_servicios, 1)} en 2021–2025)`,
        figs: [], leyenda: [{ nombre: "Industria", color: C.negro }, { nombre: "Servicios", color: C.rojo }, { nombre: "Construcción", color: C.gris }],
        fuente: FUENTE_C + " Participantes en huelgas ordinarias por cada 1.000 afiliados-año del Régimen General y Minería del Carbón del sector (banco de series de afiliación: AFI-2 por rama CNAE-93 hasta 2008; serie por sector CNAE-2009 desde 2009). Sin el sector agrario. Los funcionarios de Clases Pasivas no están en la afiliación." };
    }
    if (st.vista === "descomposicion") {
      // tres barras por periodo: empleo, huelguistas esperados con las tasas de 1986-1990, huelguistas reales
      const SECS = [["servicios", "Servicios", C.rojo], ["industria", "Industria", C.negro], ["construccion", "Construcción", C.gris]];
      const fila = (p, s) => SE.tasas.find(r => r.periodo === p && r.sector === s);
      const r0 = Object.fromEntries(SECS.map(([s]) => [s, fila(perE[0], s).part_por_1000]));
      const esperado = p => { const v = Object.fromEntries(SECS.map(([s]) => [s, fila(p, s).peso_afiliacion * r0[s]])); const t = Object.values(v).reduce((a, b) => a + b, 0);
        return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, x / t * 100])); };
      const sel = ["1986–1990", "1996–2000", "2006–2010", "2021–2025"];
      const cats = [], vals = Object.fromEntries(SECS.map(([s]) => [s, []])), grupos = [], tipoDe = [];
      sel.forEach((p, k) => {
        if (k) { cats.push(" ".repeat(k)); SECS.forEach(([s]) => vals[s].push(null)); tipoDe.push(""); }
        const i0 = cats.length;
        const esp = esperado(p);
        [["Empleo", s => fila(p, s).peso_afiliacion], ["Esperado", s => esp[s]], ["Real", s => fila(p, s).peso_huelguistas]].forEach(([nom, fn]) => {
          cats.push(`${p}·${nom}`); tipoDe.push(nom); SECS.forEach(([s]) => vals[s].push(fn(s)));
        });
        grupos.push({ t: p, i0, i1: cats.length - 1 });
      });
      svg = G.barras(g, { categorias: cats, apiladas: true, max: 100, f: v => pct(v, 0), etiquetas: "todas", alto: 420, todasEtiquetas: true, grupos,
        xEtiqueta: (c, banda) => !c.includes("·") ? "" : banda === undefined ? c.replace("·", " · ") : (banda < 40 ? { Empleo: "Emp.", Esperado: "Esp.", Real: "Real" }[c.split("·")[1]] : c.split("·")[1]),
        series: SECS.map(([s, n, c]) => ({ nombre: n, valores: vals[s], color: c })),
        notaTip: i => ({ Empleo: "<br><small>Reparto de los afiliados entre sectores</small>",
          Esperado: "<br><small>Reparto de los huelguistas si cada sector mantuviera su tasa de huelga de 1986–1990</small>",
          Real: "<br><small>Reparto real de los huelguistas</small>" })[tipoDe[i]] || "" });
      const d1 = ult(SE.descomposicion), e1 = esperado("2021–2025");
      return { svg, titulo: `Con las tasas de 1986–1990, el crecimiento del empleo habría llevado a los servicios al ${pct(e1.servicios, 0)} de los huelguistas; el resto hasta el ${pct(d1.real, 0)} lo deja la construcción, que casi no hace huelga`,
        figs: [{ n: pct(fila("2021–2025", "servicios").peso_afiliacion, 0), t: "de los afiliados son de servicios en 2021–2025 (57 % en 1986–1990)" },
               { n: pct(e1.servicios, 0), t: "de los huelguistas serían de servicios si solo hubiera cambiado el empleo" },
               { n: pct(d1.real, 0), t: "son de servicios en realidad", c: C.rojo }],
        leyenda: SECS.map(([, n, c]) => ({ nombre: n, color: c })),
        fuente: FUENTE_C + " Huelgas ordinarias, sin el sector agrario. Empleo: afiliados del Régimen General y Minería del Carbón por sector (banco de series del MITES). «Esperado»: se aplica a cada sector su tasa de huelga de 1986–1990 (industria 237, construcción 240 y servicios 116 participaciones por 1.000 afiliados) sobre el empleo de cada periodo. Cada barra suma 100 %." };
    }
    if (st.vista === "sectores") {
      const capas = [["servicios", C.rojo], ["industria", C.negro], ["construccion", C.gris], ["agrario", C.grisc]];
      svg = G.barras(g, { categorias: per, apiladas: true, f: v => pct(v, 0), max: 100, alto: 380, etiquetas: "todas",
        series: capas.map(([k, c]) => ({ nombre: NOMS[k], valores: per.map(p => P[k][p]), color: c })) });
      tit = `La industria pasa de reunir la mitad de los huelguistas en 1991–1995 (${pct(P.industria["1991–1995"], 0)}) a una cuarta parte en 2021–2026 (${pct(P.industria[ult(per)], 0)})`;
    } else {
      const ks = ["educacion", "sanidad", "administracion", "metal", "transporte", "construccion", "agrario"];
      svg = G.calor(g, { filas: ks.map(k => NOMS[k]), columnas: per, valores: ks.map(k => per.map(p => P[k][p])), vmax: 35, f: v => fmt(v, 0) });
      tit = `La educación pasa del ${pct(P.educacion[per[0]], 0)} de los huelguistas a finales de los ochenta al ${pct(P.educacion[ult(per)], 0)} en 2021–2026; el metal y la construcción pierden peso`;
    }
    return { svg, titulo: tit, figs: [],
      leyenda: st.vista === "sectores" ? [{ nombre: "Servicios", color: C.rojo }, { nombre: "Industria", color: C.negro }, { nombre: "Construcción", color: C.gris }, { nombre: "Agrario", color: C.grisc }]
        : [{ nombre: "% de los participantes del periodo (satura en 35 %)", color: C.rojo }],
      fuente: FUENTE_C + " Banco de series, fichero CNAE-93 (1986–1999; coincide exactamente con las monografías en 2000–2008), monografías (2000–2025) y mensual de agosto de 2026. Suma de participantes en huelgas ordinarias de cada periodo. Equivalencias CNAE-93 / CNAE-2009 aproximadas en metal y transporte. *2026: enero–agosto." };
  };

  // ---------------------------------------------------------------- 8. convocantes
  const ORG = { comites: "Comités y delegados", CCOO: "CCOO", UGT: "UGT", CGT: "CGT", ELA: "ELA", CIG: "CIG", USO: "USO", otros_sindicatos: "Otros sindicatos" };
  R.convocantes = (st, g) => {
    const o = st.org, Q = D.convocantes[o];
    const svg = G.lineas(g, { x: Q.anio, f: v => pct(v, 0), max: 100, alto: 340,
      series: [{ nombre: "% de las huelgas", valores: Q.huelgas, color: C.negro }, { nombre: "% de los participantes", valores: Q.participantes, color: C.rojo }] });
    const rec = (arr) => media(arr.filter((_, i) => Q.anio[i] >= 2016));
    const tit = `${ORG[o]}: figura como convocante en el ${pct(rec(Q.huelgas), 0)} de las huelgas, que reúnen el ${pct(rec(Q.participantes), 0)} de los participantes (media de 2016–2025)`;
    return { svg, titulo: tit, figs: [],
      leyenda: [{ nombre: "% de las huelgas", color: C.negro, linea: true }, { nombre: "% de los participantes", color: C.rojo, linea: true }],
      fuente: FUENTE_C + " Cuadro I.7 (2000–2013) y HUE-I.3 (2014–2025). Una huelga puede tener hasta cuatro convocantes: los porcentajes no suman 100." +
        (o === "CGT" || o === "CIG" ? " CGT y CIG solo se publican por separado desde 2014." : "") + " No hay datos de convocantes en los mensuales de 2026." };
  };

  // ---------------------------------------------------------------- 9. motivos y ámbito
  R.motivos = (st, g) => {
    const A = D.ambito, P = D.ambito_periodos, v = st.vista;
    let svg, tit, ley, fuente = FUENTE_C;
    if (v === "negociacion") {
      svg = G.lineas(g, { x: A.anio, f: v => pct(v, 0), alto: 340, series: [{ nombre: "Negociación colectiva", valores: A.pct_huelgas_negc, color: C.rojo },
        { nombre: "Motivos no estrictamente laborales", valores: A.pct_huelgas_nolab, color: C.negro }] });
      tit = "La negociación colectiva motiva entre el 43 % y el 54 % de las huelgas desde 2022, frente a un tercio en la década de 2000";
      ley = [{ nombre: "Negociación colectiva", color: C.rojo, linea: true }, { nombre: "No estrictamente laborales", color: C.negro, linea: true }];
      fuente += " % de las huelgas. 2026: enero–agosto.";
    } else if (v === "publico" || v === "ambito") {
      const [a, b, na, nb] = v === "publico" ? ["pub_huelgas", "pub_part", "% de las huelgas", "% de los participantes"] : ["emp_huelgas", "sec_part", "Huelgas de empresa: % de las huelgas", "Huelgas de sector: % de los participantes"];
      svg = G.barras(g, { categorias: P.map(p => p.periodo), f: v => pct(v, 0), max: 100, etiquetas: "total", alto: 340,
        series: [{ nombre: na, valores: P.map(p => p[a]), color: C.negro }, { nombre: nb, valores: P.map(p => p[b]), color: C.rojo }] });
      tit = v === "publico" ? `El sector público pasa del ${pct(P[0].pub_part, 0)} de los huelguistas en 2000–2004 al ${pct(ult(P).pub_part, 0)} en 2023–2026, aunque solo convoca una de cada seis huelgas`
        : `Más de nueve de cada diez huelgas son de empresa en todos los periodos; las de sector reúnen entre el ${pct(Math.min(...P.map(p => p.sec_part)), 0)} y el ${pct(Math.max(...P.map(p => p.sec_part)), 0)} de los participantes`;
      ley = [{ nombre: na, color: C.negro }, { nombre: nb, color: C.rojo }];
      fuente += " Suma de cada periodo, para que una sola huelga grande no distorsione la tendencia. Huelgas ordinarias. *2026: enero–agosto.";
    } else if (v === "duracion") {
      const k = A.anio.map((y, i) => i).filter(i => A.anio[i] <= 2025);
      svg = G.lineas(g, { x: k.map(i => A.anio[i]), f: v => pct(v, 0), alto: 340, series: [{ nombre: "1 día", valores: k.map(i => A.pct_d1[i]), color: C.negro },
        { nombre: "Sin terminar al cerrar el año", valores: k.map(i => A.pct_dnt[i]), color: C.rojo }] });
      tit = "Crecen las huelgas que siguen abiertas al acabar el año: del 3 % en 2000–2005 al 17 % en 2024–2025";
      ley = [{ nombre: "Huelgas de 1 día", color: C.negro, linea: true }, { nombre: "Sin terminar a 31 de diciembre", color: C.rojo, linea: true }];
      fuente += " % de las huelgas. No hay datos de duración en los mensuales de 2026.";
    } else {
      const k = A.anio.map((y, i) => i).filter(i => A.anio[i] <= 2025);
      svg = G.lineas(g, { x: k.map(i => A.anio[i]), f: v => pct(v, 0), alto: 340, hitos: [{ x: 2013.6, t: "Cambio de cuestionario (2014)" }],
        series: [{ nombre: "Con acuerdo", valores: k.map(i => A.pct_huelgas_acuerdo[i]), color: C.rojo }] });
      tit = "Cada vez menos huelgas terminan con acuerdo: del 40 % en la década de 2000 al 21 % en 2019–2025";
      ley = [{ nombre: "% de huelgas terminadas con acuerdo", color: C.rojo, linea: true }];
      fuente += " Hasta 2013 «con acuerdo» incluye «sin predominio de ninguna de las partes»: la serie tiene un salto en 2014.";
    }
    return { svg, titulo: tit, figs: [], leyenda: ley, fuente };
  };

  // ---------------------------------------------------------------- 10. territorio
  R.territorio = (st, g) => {
    let svg, tit, ley, fuente;
    if (st.vista === "intensidad") {
      const cols = Object.keys(D.ccaa_tasa[0]).filter(k => k !== "grupo").sort();
      const filas = D.ccaa_tasa.filter(r => r.grupo !== "Ceuta" && r.grupo !== "Melilla")
        .map(r => ({ ...r, m: media(cols.map(c => r[c]).filter(v => v != null)) })).sort((a, b) => b.m - a.m);
      svg = G.calor(g, { filas: filas.map(r => r.grupo), columnas: cols.map(c => c === "2026" ? "2026*" : c), valores: filas.map(r => cols.map(c => r[c])), vmax: 200, f: v => fmt(v, 0) });
      const nPV = cols.filter(c => filas.reduce((b, r) => (r[c] ?? -1) > (b[c] ?? -1) ? r : b).grupo === "País Vasco").length;
      tit = `El País Vasco encabeza la intensidad huelguística en ${nPV} de los ${cols.length} años; de media le siguen ${filas[1].grupo}, ${filas[2].grupo} y ${filas[3].grupo}`;
      ley = [{ nombre: "Jornadas por 1.000 afiliados (satura en 200)", color: C.rojo }];
      fuente = FUENTE_S + " Con huelgas generales." + FUENTE_AFI + " *2026: enero–octubre.";
    } else if (st.vista === "peso") {
      const B = D.ccaa_peso, ks = Object.keys(B.b).sort((x, y) => B.b[y] - B.b[x]);
      svg = G.hbarras(g, { etiquetas: ks, f: v => pct(v, 1), fEje: v => pct(v, 0), margenIzq: 170,
        series: [{ nombre: B.periodo_b, valores: ks.map(k => B.b[k]), color: C.rojo }, { nombre: B.periodo_a, valores: ks.map(k => B.a[k]), color: C.gris }] });
      tit = `El País Vasco concentra más de una de cada cuatro huelgas (${pct(B.b["País Vasco"], 1)} en 2016–2025); Cataluña y Madrid le siguen a distancia`;
      ley = [{ nombre: "2016–2025", color: C.rojo }, { nombre: "2000–2009", color: C.gris }];
      fuente = FUENTE_C + " % de las huelgas con repercusión en cada comunidad (media anual): una huelga que afecta a varias comunidades cuenta en cada una.";
    } else {
      const P = D.provincias2026.slice(0, 20), med = T26["TOTAL"].jornadas_por_1000_afiliados;
      svg = G.hbarras(g, { etiquetas: P.map(p => p.categoria), f: v => fmt(v, 1), fEje: v => fmt(v), margenIzq: 150, ref: { v: med, t: `España: ${fmt(med, 1)}` },
        colores: P.map(p => p.categoria.startsWith("Castell") ? C.rojo : C.gris), series: [{ nombre: "Jornadas por 1.000 afiliados", valores: P.map(p => p.jornadas_por_1000_afiliados), color: C.gris }] });
      const pos = D.provincias2026.findIndex(p => p.categoria.startsWith("Castell")) + 1;
      tit = `Castellón es la ${pos}.ª provincia con más intensidad huelguística en 2026, tras ${D.provincias2026[0].categoria.replace("Araba/", "")} y ${D.provincias2026[1].categoria === "Guipúzcoa" ? "Gipuzkoa" : D.provincias2026[1].categoria}`;
      ley = [{ nombre: "Castellón", color: C.rojo }, { nombre: "Resto de provincias (las 20 primeras)", color: C.gris }];
      fuente = FUENTE_S + " HUE-SS-5, provincia de cotización, enero–octubre de 2026, con huelgas generales.";
    }
    return { svg, titulo: tit, figs: [], leyenda: ley, fuente };
  };

  // ---------------------------------------------------------------- 11. Castellón
  R.castellon = (st, g) => {
    const K = D.castellon;
    let svg, tit, ley, fuente, figs = [];
    if (st.vista === "huelgas") {
      const n = K.conf.anio.length;
      svg = G.barras(g, { categorias: K.conf.anio, series: [{ nombre: "Huelgas", valores: K.conf.huelgas, color: C.negro, colorResalte: C.gris }], resaltar: [n - 1],
        etiquetas: "total", alto: 340, notaTip: i => `<br>Participantes: ${fmt(K.conf.participantes[i])}<br>Jornadas: ${fmt(K.conf.jornadas[i])}` });
      const a = media(sumaIdx(K.conf.huelgas, K.conf.anio, 2000, 2009)), b = media(sumaIdx(K.conf.huelgas, K.conf.anio, 2014, 2025));
      tit = `Castellón pasa de ${fmt(a)} huelgas al año de media en 2000–2009 a ${fmt(b)} en 2014–2025`;
      ley = [{ nombre: "Huelgas con repercusión en la provincia", color: C.negro }, { nombre: "2026 (enero–agosto)", color: C.gris }];
      fuente = FUENTE_C + " Repercusión territorial en la provincia. 2002 incluye la huelga general del 20-J.";
    } else if (st.vista === "ss") {
      const n = K.ss.anio.length;
      svg = G.barras(g, { categorias: K.ss.anio, series: [{ nombre: "Jornadas no trabajadas", valores: K.ss.jornadas, color: C.negro, colorResalte: C.rojo }], resaltar: [n - 1],
        etiquetas: "total", alto: 340, notaTip: i => `<br>Participantes: ${fmt(K.ss.participantes[i])}` });
      tit = `En 2026 Castellón multiplica por ${fmt(ult(K.ss.jornadas) / K.ss.jornadas[2], 0)} las jornadas de huelga de 2024, su anterior máximo desde 2022`;
      ley = [{ nombre: "Jornadas (Seguridad Social)", color: C.negro }, { nombre: "2026 (enero–octubre)", color: C.rojo }];
      fuente = FUENTE_S + " Provincia de cotización, con huelgas generales. La serie provincial empieza en 2022.";
      figs = [{ n: fmt(ult(K.ss.jornadas)), t: "jornadas en enero–octubre de 2026", c: C.rojo }, { n: fmt(ult(K.ss.participantes)), t: "participantes en 2026" }];
    } else {
      const x = K.tasa_es.anio.filter(a => a >= 2019);
      const al = s => x.map(a => { const i = s.anio.indexOf(a); return i < 0 ? null : s.valor[i]; });
      svg = G.lineas(g, { x, f: v => fmt(v, 1), alto: 360, series: [
        { nombre: "Castellón", valores: al(K.tasa["Castellón"]), color: C.rojo, ancho: 3 },
        { nombre: "Valencia", valores: al(K.tasa["Valencia"]), color: C.gris, ancho: 1.6 },
        { nombre: "Alicante", valores: al(K.tasa["Alicante"]), color: C.grisc, ancho: 1.6 },
        { nombre: "C. Valenciana", valores: al(K.tasa_cv), color: C.negro, ancho: 1.6, discontinua: true, sinMarcas: true },
        { nombre: "España", valores: al(K.tasa_es), color: C.negro, ancho: 1.2, sinMarcas: true }], unidad: "Jornadas por cada 1.000 afiliados" });
      const c = K.tasa["Castellón"], es = K.tasa_es;
      tit = `Castellón estuvo por debajo de la media española en 2022, 2023 y 2025; en 2026 se dispara a ${fmt(ult(c.valor), 1)} jornadas por 1.000 afiliados, más del doble de la media`;
      ley = [{ nombre: "Castellón", color: C.rojo, linea: true }, { nombre: "Valencia", color: C.gris, linea: true }, { nombre: "Alicante", color: C.grisc, linea: true },
             { nombre: "C. Valenciana", color: C.negro, disc: true }, { nombre: "España", color: C.negro, linea: true }];
      fuente = FUENTE_S + " Provincias desde 2022; comunidad y España desde 2019. Con huelgas generales." + FUENTE_AFI + " 2026: enero–octubre.";
    }
    return { svg, titulo: tit, figs, leyenda: ley, fuente };
  };

  // ---------------------------------------------------------------- 12. dos fuentes
  R.fuentes2 = (st, g) => {
    const F = D.dos_fuentes;
    const svg = G.lineas(g, { x: F.anio, f: v => fmt(v / 1000) + " mil", alto: 320,
      series: [{ nombre: "Conflictos", valores: F.conflictos, color: C.negro }, { nombre: "Seguridad Social", valores: F.ss, color: C.rojo }] });
    return { svg, titulo: "Las dos estadísticas no coinciden ni en nivel ni en tendencia: hay que leer cada una por separado", figs: [],
      leyenda: [{ nombre: "Conflictos desarrollados (autoridades laborales)", color: C.negro, linea: true }, { nombre: "Afiliados en huelga (Seguridad Social)", color: C.rojo, linea: true }],
      fuente: "Fuente: MITES. Participantes en huelgas ordinarias (sin generales) según cada estadística." };
  };

  // ---------------------------------------------------------------- motor común
  function pinta(id) {
    const s = document.getElementById(id), g = s.querySelector(".graf");
    const out = R[id](estado[id], g);
    svgs[id] = out;
    s.querySelector("h2").textContent = out.titulo;
    const fg = s.querySelector(".figs");
    if (fg) fg.innerHTML = (out.figs || []).map(f => `<div><div class="fig-n" style="color:${f.c || C.negro}">${f.n}</div><div class="fig-t">${f.t}</div></div>`).join("");
    G.leyenda(s.querySelector(".leyenda"), out.leyenda || []);
    s.querySelector(".fuente").textContent = out.fuente;
  }
  document.querySelectorAll("section.sec[data-graf]").forEach(s => {
    const id = s.id; estado[id] = {};
    s.querySelectorAll(".seg").forEach(seg => {
      const clave = seg.dataset.clave;
      const on = seg.querySelector('[aria-pressed="true"]') || seg.querySelector("button");
      estado[id][clave] = on.dataset.v;
      seg.querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
        seg.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
        estado[id][clave] = b.dataset.v; G.tipHide(); pinta(id);
      }));
    });
    const msg = s.querySelector(".msg");
    s.querySelector(".dlb")?.addEventListener("click", () => G.descargar(svgs[id].svg, "huelgas-" + id, svgs[id].titulo, svgs[id].fuente));
    s.querySelector(".cpb")?.addEventListener("click", async () => {
      try { await G.copiar(svgs[id].svg, svgs[id].titulo, svgs[id].fuente); msg.textContent = "Imagen copiada"; }
      catch (e) { msg.textContent = "Tu navegador no permite copiar imágenes; usa «Descargar»"; }
      setTimeout(() => msg.textContent = "", 2500);
    });
    pinta(id);
  });
  let t0; window.addEventListener("resize", () => { clearTimeout(t0); t0 = setTimeout(() => Object.keys(estado).forEach(pinta), 180); });

  // índice: resalta la sección visible
  const enlaces = [...document.querySelectorAll("nav.indice a")];
  const obs = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) enlaces.forEach(a => a.classList.toggle("activo", a.getAttribute("href") === "#" + e.target.id));
  }), { rootMargin: "-40% 0px -55% 0px" });
  document.querySelectorAll("section.sec").forEach(s => obs.observe(s));
})();
