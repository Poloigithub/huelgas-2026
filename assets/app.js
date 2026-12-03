/* Web «¿Quién hace huelga en España?» · @poloi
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

  // gobiernos (fecha de toma de posesión -> año decimal)
  const anioDec = f => { const [y, m, d] = f.split("-").map(Number); return y + (m - 1) / 12 + (d - 1) / 365; };
  const COL_PART = { PSOE: "#fbe3dc", PP: "#e6e9ef", UCD: "#efefef" };
  const GOB = D.gobiernos.map(gb => ({ x0: anioDec(gb.inicio), x1: gb.fin ? anioDec(gb.fin) : null, t: `${gb.presidente} (${gb.partido})`,
    corto: gb.presidente, color: COL_PART[gb.partido] }));

  // ---------------------------------------------------------------- 1. evolución larga
  R.evolucion = (st, g) => {
    const L = D.larga, x = L.anio, n = x.length;
    const m = st.metrica;
    const div = m === "huelgas" ? 1 : 1e6;
    const ordi = L[m].map((v, i) => (v - (L[m + "_gen"][i] || 0)) / div);
    const gen = L[m + "_gen"].map(v => (v || 0) / div);
    const FALT = Object.fromEntries(D.generales_faltan.map(r => [r.anio, r]));
    const sumar = st.faltan === "si" && m !== "huelgas";
    const falt = x.map(a => sumar && FALT[a] ? FALT[a][m] / div : null);
    const f = m === "huelgas" ? (v => fmt(v)) : (v => fmt(v, 1));
    const series = [{ nombre: "Huelgas ordinarias", valores: ordi, color: C.negro, colorResalte: C.gris }, { nombre: "Huelgas generales", valores: gen, color: C.rojo }];
    if (sumar) series.push({ nombre: "Generales que esta estadística no recoge (Seguridad Social)", valores: falt, color: "#f2a38c" });
    const svg = G.barras(g, {
      categorias: x, apiladas: true, f, unidad: m === "huelgas" ? "Huelgas desarrolladas" : (m === "jornadas" ? "Millones de jornadas no trabajadas" : "Millones de participantes"),
      series, resaltar: [n - 1], hitos: st.hitos === "boe" ? HITOS : [], bandas: st.hitos === "gobiernos" ? GOB : [], alto: 420,
      notaTip: i => (st.hitos === "gobiernos" ? `<br><small>Gobierno: ${GOB.filter(gb => gb.x0 < x[i] + 1 && (gb.x1 ?? 1e9) > x[i]).map(gb => gb.t).join(" → ")}</small>` : "") +
        (x[i] < 1986 ? "<br><small>Hasta 1985 no se separan las huelgas generales</small>" : "") +
        (x[i] === 2010 ? "<br><small>El 29-S de 2010 no está en esta estadística ni hay dato de la Seguridad Social (empieza en 2012)</small>" : "") +
        (FALT[x[i]] && sumar ? `<br><small>Generales añadidas (Seguridad Social): ${FALT[x[i]].convocatorias.join(", ")}</small>` : "") +
        (x[i] === 2026 ? "<br><small>2026: conflictos enero–agosto; generales de la Seguridad Social enero–octubre. Provisional</small>" : "") +
        (x[i] >= 2017 ? "<br><small>Desde 2017 la estadística de conflictos excluye generales y huelgas de sector estatales</small>" : "") });
    const tot = x.map((a, i) => (ordi[i] + gen[i] + (falt[i] || 0)) * div);
    const maxDesde = a0 => Math.max(...tot.filter((_, i) => x[i] >= a0));
    const tit = {
      jornadas: sumar
        ? (() => { const v = maxDesde(2005), a = x[tot.indexOf(v)];
            return `Los grandes picos los marcan las huelgas generales; desde 2005, el año con más jornadas perdidas es ${a} (${fmt(v / 1e6, 1)} millones), el de ${FALT[a] ? "las generales del " + FALT[a].convocatorias.join(" y el ") : "más huelga"}`; })()
        : "Los grandes picos los marcan las huelgas generales; desde 2005 ningún año llega a 1,6 millones de jornadas",
      huelgas: `Se convocan menos huelgas: más de 1.000 al año hasta 1993 y entre ${fmt(Math.min(...sumaIdx(L.huelgas, x, 2014, 2025)))} y ${fmt(Math.max(...sumaIdx(L.huelgas, x, 2014, 2025)))} desde 2014`,
      participantes: "Las huelgas generales de 1988, 1992, 1994 y 2002 movilizaron cada una entre 3,8 y 5 millones de participantes"
    }[m];
    const iMax = L.jornadas.indexOf(Math.max(...L.jornadas));
    const ley = [{ nombre: "Huelgas ordinarias", color: C.negro }, { nombre: "Huelgas generales", color: C.rojo }];
    if (sumar) ley.push({ nombre: "Generales que esta estadística no recoge (dato de la Seguridad Social)", color: "#f2a38c" });
    ley.push({ nombre: "2026 (enero–agosto)", color: C.gris });
    if (st.hitos === "gobiernos") ley.push({ nombre: "Fondo: gobiernos del PSOE", color: COL_PART.PSOE }, { nombre: "del PP", color: COL_PART.PP });
    return { svg, titulo: tit,
      figs: [{ n: fmt(L.jornadas[iMax] / 1e6, 1) + " M", t: `jornadas perdidas en ${x[iMax]}, el máximo de la serie (14-D)` },
             { n: fmt(L.huelgas[x.indexOf(2025)]), t: "huelgas en 2025, frente a 1.551 en 1991" },
             { n: fmt(L.huelgas[n - 1]), t: "huelgas entre enero y agosto de 2026", c: C.rojo }],
      leyenda: ley,
      explica: m === "huelgas" ? "Las huelgas generales que faltan solo se pueden añadir en participantes y jornadas: la Seguridad Social no cuenta huelgas, sino personas en huelga." : "",
      fuente: FUENTE_C + " Banco de series (1982–1999), monografías anuales (2000–2025) y mensual de agosto de 2026." +
        (sumar ? " Capa clara: huelgas generales que la estadística de conflictos no recoge (29-M y 14-N de 2012 y todas desde 2017), con el dato de afiliados a la Seguridad Social en huelga (suma de las convocatorias de cada año); es otra fuente y otro método, por eso va aparte. El 29-S de 2010 no tiene dato en ninguna de las dos." : "") +
        (st.hitos === "gobiernos" ? " Fondo: presidente del Gobierno desde su toma de posesión (Sánchez, en funciones desde el 30 de noviembre de 2026)." : "") +
        (st.hitos === "boe" ? " Las líneas punteadas marcan la fecha de normas en el BOE (referencia temporal, no causa)." : "") };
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
      explica: `<strong>La línea discontinua es la referencia:</strong> ${k === "edad_media" ? "la edad media" : "el mismo porcentaje"} entre todas las personas afiliadas a la Seguridad Social en 2026 (${I.f(I.ref)}). ` +
        `Si la línea roja va por encima, ese grupo pesa más entre quienes hacen huelga que en el empleo; si va por debajo, pesa menos. ` +
        `Es una línea fija porque el Ministerio solo publica estas tasas por rasgo desde 2026.`,
      leyenda: [{ nombre: "Quienes hacen huelga", color: C.rojo, linea: true }, { nombre: "Personas afiliadas, 2026 (referencia)", color: C.negro, disc: true }],
      fuente: FUENTE_S + " Con huelgas generales. *2018 deducido de las variaciones interanuales publicadas en diciembre de 2019 (sin datos de actividad). 2026: enero–octubre. Edad media estimada con el punto medio de cada tramo de cinco años." };
  };

  // ---------------------------------------------------------------- 5. jóvenes, mujeres y hombres
  R.jovenes = (st, g) => {
    const e = st.edad, med = st.medida;
    if (e === "quinq") {
      const Q = D.edad_quinq_2026, v = Q.map(r => r[med]);
      const fq = med === "part100" ? (z => fmt(z, 2)) : (z => fmt(z, 1));
      const iMax = v.indexOf(Math.max(...v));
      const svg = G.barras(g, { categorias: Q.map(r => r.tramo), f: fq, etiquetas: "total", alto: 340, resaltar: [iMax], todasEtiquetas: true,
        unidad: med === "part100" ? "Participaciones por cada 100 afiliados" : "Jornadas por cada 1.000 afiliados",
        series: [{ nombre: med === "part100" ? "Participaciones por 100 afiliados" : "Jornadas por 1.000 afiliados", valores: v, color: C.negro, colorResalte: C.rojo }],
        notaTip: i => `<br><small>Participantes: ${fmt(Q[i].participantes)} · Afiliados: ${fmt(Q[i].afiliados)}</small>` });
      const r25 = Q.find(r => r.tramo === "25–29")[med], r50 = Q.find(r => r.tramo === "50–54")[med];
      return { svg, titulo: `Dentro del tramo de 25 a 54 años hay mucha diferencia: la huelga alcanza su máximo entre los ${Q[iMax].tramo.replace("–", " y los ")} años y es un ${fmt((1 - r50 / v[iMax]) * 100)} % menor entre los 50 y los 54 (2026)`,
        figs: [{ n: fq(Q[iMax][med]), t: `de ${Q[iMax].tramo} años, el máximo`, c: C.rojo }, { n: fq(r25), t: "de 25 a 29 años" }, { n: fq(r50), t: "de 50 a 54 años" }],
        explica: "La afiliación por <strong>sexo y edad</strong> solo se publica en cuatro tramos (16–19, 20–24, 25–54 y 55 y más), por eso las otras vistas usan 25–54. " +
          "Para ver dentro de ese tramo, esta vista usa las tasas oficiales de 2026 por tramos de cinco años, que el Ministerio publica desde 2026 y sin separar por sexo. 2026: enero–octubre, provisional.",
        leyenda: [{ nombre: "Tramo con más huelga", color: C.rojo }, { nombre: "Resto", color: C.negro }],
        fuente: FUENTE_S + " HUE-SS-5, acumulado enero–octubre de 2026, con huelgas generales. Participaciones por 100 afiliados = participantes ÷ afiliados implícitos en la tasa oficial (jornadas ÷ jornadas por 1.000 afiliados)." };
    }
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
    const PASOS = {
      empleo: "<strong>Paso 1. Cómo ha cambiado el empleo.</strong> Antes de mirar la huelga, hay que ver dónde trabaja la gente. Cada barra es un año y reparte a los afiliados por cuenta ajena entre industria, construcción y servicios. La industria y la construcción pierden peso; los servicios pasan a ser cuatro de cada cinco empleos.",
      sectores: "<strong>Paso 2. Quién hace huelga.</strong> El mismo reparto, pero de los huelguistas. Cada barra suma los participantes de cinco años, porque una sola huelga grande puede mover todo el reparto de un año. Los servicios ganan peso entre los huelguistas, igual que en el empleo.",
      tasas: "<strong>Paso 3. Huelga por afiliado.</strong> Para quitar el efecto del tamaño de cada sector, se dividen los huelguistas de cada sector entre sus afiliados. Así se ve qué sector hace más huelga en proporción a su plantilla: la industria sigue haciendo el doble que los servicios.",
      descomposicion: "<strong>Paso 4. ¿Empleo o cambio de sujeto?</strong> Tres barras por periodo: <em>Empleo</em> (reparto de los afiliados), <em>Esperado</em> (cómo se repartirían los huelguistas si cada sector mantuviera su tasa de huelga de 1986–1990) y <em>Real</em>. Si «Esperado» y «Real» se parecen, el cambio lo explica el empleo; la diferencia es lo que ha cambiado quién hace huelga.",
      actividades: "<strong>Actividades.</strong> Peso de cada actividad entre los huelguistas de cada periodo (más oscuro, más peso). La educación, la sanidad y la Administración ganan; el metal y la construcción pierden."
    };
    if (st.vista === "empleo") {
      const E = D.empleo_sector, an = E.anio;
      const sh = k => E[k].map((v, i) => v / E.no_agrario[i] * 100);
      const capas = [["servicios", "Servicios", C.rojo], ["industria", "Industria", C.negro], ["construccion", "Construcción", C.gris]];
      svg = G.barras(g, { categorias: an, apiladas: true, max: 100, f: v => pct(v, 0), alto: 380,
        series: capas.map(([k, n, c]) => ({ nombre: n, valores: sh(k), color: c })),
        notaTip: i => `<br><small>Afiliados: ${fmt(E.no_agrario[i])} (industria ${fmt(E.industria[i])}, construcción ${fmt(E.construccion[i])}, servicios ${fmt(E.servicios[i])})</small>` });
      const s0 = sh("servicios")[0], s1 = ult(sh("servicios")), i0 = sh("industria")[0], i1 = ult(sh("industria"));
      return { svg, titulo: `El empleo se ha ido a los servicios: del ${pct(s0, 0)} de los afiliados en ${an[0]} al ${pct(s1, 0)} en ${ult(an)}; la industria baja del ${pct(i0, 0)} al ${pct(i1, 0)}`,
        figs: [{ n: pct(s1, 0), t: `de los afiliados trabajan en los servicios en ${ult(an)}`, c: C.rojo }, { n: pct(i1, 0), t: `en la industria (${pct(i0, 0)} en ${an[0]})` },
               { n: fmt(ult(E.no_agrario) / 1e6, 1) + " M", t: `afiliados por cuenta ajena en ${ult(an)}, frente a ${fmt(E.no_agrario[0] / 1e6, 1)} M en ${an[0]}` }],
        explica: PASOS.empleo,
        leyenda: capas.map(([, n, c]) => ({ nombre: n, color: c })),
        fuente: "Fuente: MITES, banco de series de afiliación a la Seguridad Social. Afiliados del Régimen General y Minería del Carbón por sector, media anual de datos mensuales: hoja AFI-2 por rama CNAE-93 (1986–2008) y serie por sector CNAE-2009 (2009–2025). Sin el sector agrario, cuyos asalariados estuvieron fuera del Régimen General hasta 2012. El salto de 2008–2009 es en parte el cambio de clasificación." };
    }
    if (st.vista === "tasas") {
      const tv = (sec) => perE.map(p => SE.tasas.find(r => r.periodo === p && r.sector === sec).part_por_1000);
      svg = G.barras(g, { categorias: perE, f: v => fmt(v, 0), etiquetas: "total", alto: 380, unidad: "Participaciones en huelga por cada 1.000 afiliados",
        series: [{ nombre: "Industria", valores: tv("industria"), color: C.negro }, { nombre: "Servicios", valores: tv("servicios"), color: C.rojo },
                 { nombre: "Construcción", valores: tv("construccion"), color: C.gris }] });
      const d0 = SE.descomposicion[0], d1 = ult(SE.descomposicion);
      return { svg, titulo: `Por cada afiliado, la industria sigue haciendo el doble de huelga que los servicios (${fmt(d0.ratio_industria_servicios, 1)} veces en 1986–1990, ${fmt(d1.ratio_industria_servicios, 1)} en 2021–2025)`,
        figs: [], explica: PASOS.tasas, leyenda: [{ nombre: "Industria", color: C.negro }, { nombre: "Servicios", color: C.rojo }, { nombre: "Construcción", color: C.gris }],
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
        explica: PASOS.descomposicion,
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
    return { svg, titulo: tit, figs: [], explica: PASOS[st.vista],
      leyenda: st.vista === "sectores" ? [{ nombre: "Servicios", color: C.rojo }, { nombre: "Industria", color: C.negro }, { nombre: "Construcción", color: C.gris }, { nombre: "Agrario", color: C.grisc }]
        : [{ nombre: "% de los participantes del periodo (satura en 35 %)", color: C.rojo }],
      fuente: FUENTE_C + " Banco de series, fichero CNAE-93 (1986–1999; coincide exactamente con las monografías en 2000–2008), monografías (2000–2025) y mensual de agosto de 2026. Suma de participantes en huelgas ordinarias de cada periodo. Equivalencias CNAE-93 / CNAE-2009 aproximadas en metal y transporte. *2026: enero–agosto." };
  };

  // ---------------------------------------------------------------- 8. convocantes
  const ORG = { comites: "Comités y delegados", CCOO: "CCOO", UGT: "UGT", CGT: "CGT", ELA: "ELA", CIG: "CIG", USO: "USO", otros_sindicatos: "Otros sindicatos" };
  const COL_ORG = { comites: "#767676", CCOO: "#e8401a", UGT: "#1a1a1a", CGT: "#2b4c7e", ELA: "#2a8c82", CIG: "#c99a2e", USO: "#7a4b8c", otros_sindicatos: "#bdbdbd" };
  R.convocantes = (st, g) => {
    const orgs = st.orgs, m = st.medida, anio = D.convocantes.CCOO.anio;
    const suav = st.suavizar === "si";
    const al = o => { const Q = D.convocantes[o]; return anio.map(a => { const i = Q.anio.indexOf(a); return i < 0 ? null : Q[m][i]; }); };
    const mm3 = v => v.map((z, i) => z == null ? null : media(v.slice(Math.max(0, i - 1), i + 2).filter(y => y != null)));
    const series = orgs.map(o => ({ nombre: ORG[o], valores: suav ? mm3(al(o)) : al(o), color: COL_ORG[o], ancho: o === "CGT" ? 3 : 2 }));
    const svg = G.lineas(g, { x: anio, f: v => pct(v, 0), min: 0, alto: 380, series, unidad: { huelgas: "% de las huelgas", participantes: "% de los participantes", jornadas: "% de las jornadas" }[m] });
    const rec = o => { const Q = D.convocantes[o]; return media(Q[m].filter((_, i) => Q.anio[i] >= 2016)); };
    const orden = [...orgs].sort((a, b) => rec(b) - rec(a));
    const que = { huelgas: "de las huelgas", participantes: "de los participantes", jornadas: "de las jornadas perdidas" }[m];
    const lista = orden.map((o, k) => `${k === 0 ? ORG[o].replace("Comités y delegados", "los comités y delegados") : ORG[o]}, ${k === 0 ? "en el " : ""}${pct(rec(o), 0)}`);
    const tit = orden.length === 1 ? `${ORG[orden[0]]} figura como convocante en el ${pct(rec(orden[0]), 0)} ${que} (media de 2016–2025)`
      : `En 2016–2025, ${lista[0]} ${que}; ${lista.slice(1, -1).join("; ")}${lista.length > 2 ? "; y " : " y "}${lista[lista.length - 1]} (media anual)`;
    return { svg, titulo: tit, figs: [],
      explica: "Pulsa varios convocantes para compararlos. Una huelga puede tener hasta cuatro convocantes, así que los porcentajes no suman 100." +
        (m !== "huelgas" && !suav ? " Estos porcentajes saltan mucho de un año a otro porque una sola huelga grande los mueve: «Media de 3 años» lo suaviza." : "") +
        (suav ? " Cada punto es la media del año, el anterior y el siguiente." : ""),
      leyenda: orgs.map(o => ({ nombre: ORG[o], color: COL_ORG[o], linea: true })),
      fuente: FUENTE_C + " Cuadro I.7 (2000–2013) y HUE-I.3 (2014–2025). Una huelga puede tener hasta cuatro convocantes: los porcentajes no suman 100." +
        (orgs.includes("CGT") || orgs.includes("CIG") ? " CGT y CIG solo se publican por separado desde 2014." : "") + " No hay datos de convocantes en los mensuales de 2026." };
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
    let svg, tit, ley, fuente, figs = [], explica = "";
    const V = D.cv2026, PRV = [["Castellón", C.rojo, 3], ["Valencia", C.negro, 1.8], ["Alicante", C.gris, 1.8]];
    const prov = n => V.provincias.find(r => r.provincia === n);
    const EDU = "Por las fechas, el salto de 2026 coincide con la <strong>huelga indefinida de la educación pública valenciana</strong> de mayo y junio: en mayo la Comunitat Valenciana pierde " +
      `${fmt(V.tasa_mes_cv[4], 1)} jornadas por cada 1.000 afiliados, frente a ${fmt(V.tasa_mes_es[4], 1)} en el conjunto de España, y la educación pierde en toda España ${fmt(V.tasa_mes_educ[4], 1)} jornadas por 1.000 afiliados, su máximo del año. ` +
      "La estadística no cruza provincia y actividad, así que la atribución sale de las fechas, no de un dato directo.";
    if (st.vista === "mes") {
      const meses = V.meses.slice(0, V.acum.Castellón.jornadas_acum.length);
      svg = G.lineas(g, { x: meses.map((_, i) => i + 1), xEtiqueta: i => meses[i - 1].slice(0, 3), f: v => fmt(v, 1), alto: 360, unidad: "Jornadas acumuladas por cada 1.000 afiliados",
        series: PRV.map(([n, c, w]) => ({ nombre: n, valores: V.acum[n].jornadas_acum.map(j => j / prov(n).afiliados * 1000), color: c, ancho: w })) });
      const c5 = V.acum.Castellón.jornadas_acum[4], c7 = V.acum.Castellón.jornadas_acum[6], c10 = ult(V.acum.Castellón.jornadas_acum);
      tit = `Castellón pasa de ${fmt(c5)} jornadas de huelga acumuladas hasta mayo a ${fmt(c7)} hasta julio: el salto llega con la huelga de la educación pública valenciana`;
      figs = [{ n: fmt(V.tasa_mes_cv[4], 1), t: "jornadas por 1.000 afiliados en mayo en la Comunitat Valenciana", c: C.rojo },
              { n: fmt(V.tasa_mes_es[4], 1), t: "en el conjunto de España ese mismo mes" },
              { n: pct((c7 - c5) / c10 * 100, 0), t: "de las jornadas de Castellón de 2026 se suman entre las publicaciones de junio y julio" }];
      ley = PRV.map(([n, c]) => ({ nombre: n, color: c, linea: true }));
      explica = EDU + " Cada punto es el acumulado del año tal como se publicó ese mes; las publicaciones posteriores pueden revisarlo un poco.";
      fuente = FUENTE_S + " HUE-SS-4 de cada publicación mensual de 2026 (acumulado del año, provincia de cotización), con huelgas generales; afiliados implícitos en la tasa oficial de enero–octubre. Tasa mensual de la Comunitat y de España: HUE-SS-8.";
      return { svg, titulo: tit, figs, leyenda: ley, fuente, explica };
    }
    if (st.vista === "provincias") {
      const ind = [["Participaciones por cada 100 afiliados", r => r.participantes / r.afiliados * 100, 1], ["Jornadas por cada 1.000 afiliados", r => r.jorn1000, 1],
                   ["Jornadas por participante", r => r.jornadas / r.participantes, 1]];
      const k = ({ part: 0, jorn: 1, dias: 2 })[st.medidaP || "part"];
      const orden = ["Castellón", "Valencia", "Alicante"];
      svg = G.hbarras(g, { etiquetas: orden, f: v => fmt(v, ind[k][2]), colores: [C.rojo, C.negro, C.gris], alto: 200,
        series: [{ nombre: ind[k][0], valores: orden.map(n => ind[k][1](prov(n))), color: C.negro }] });
      const c = prov("Castellón"), va = prov("Valencia"), al = prov("Alicante");
      const pp = r => r.participantes / r.afiliados * 100, dd = r => r.jornadas / r.participantes;
      tit = `En 2026 Castellón tiene más huelguistas por afiliado que Valencia y Alicante (${fmt(pp(c), 1)} de cada 100, frente a ${fmt(pp(va), 1)} y ${fmt(pp(al), 1)}) y cada uno para más días (${fmt(dd(c), 1)} jornadas, frente a ${fmt(dd(va), 1)} y ${fmt(dd(al), 1)})`;
      figs = orden.map((n, i) => ({ n: fmt(prov(n).participantes), t: `participantes en ${n} (${fmt(prov(n).jornadas)} jornadas)`, c: i ? C.negro : C.rojo }));
      ley = [];
      explica = "Las tres provincias tienen tamaños muy distintos, así que se comparan en proporción a sus afiliados. Cambia la medida con los botones. " + EDU;
      fuente = FUENTE_S + " HUE-SS-5, acumulado enero–octubre de 2026, provincia de cotización, con huelgas generales. Participaciones por 100 afiliados = participantes ÷ afiliados implícitos en la tasa oficial.";
      return { svg, titulo: tit, figs, leyenda: ley, fuente, explica };
    }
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
      tit = `Castellón estuvo por debajo de la media española en 2022, 2023 y 2025; en 2026, con la huelga de la educación pública valenciana, se dispara a ${fmt(ult(c.valor), 1)} jornadas por 1.000 afiliados, más del doble de la media`;
      explica = EDU;
      ley = [{ nombre: "Castellón", color: C.rojo, linea: true }, { nombre: "Valencia", color: C.gris, linea: true }, { nombre: "Alicante", color: C.grisc, linea: true },
             { nombre: "C. Valenciana", color: C.negro, disc: true }, { nombre: "España", color: C.negro, linea: true }];
      fuente = FUENTE_S + " Provincias desde 2022; comunidad y España desde 2019. Con huelgas generales." + FUENTE_AFI + " 2026: enero–octubre.";
    }
    return { svg, titulo: tit, figs, leyenda: ley, fuente, explica };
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
    let ex = s.querySelector(".explica");
    if (!ex) { ex = document.createElement("p"); ex.className = "explica"; s.querySelector(".graf").before(ex); }
    ex.innerHTML = out.explica || ""; ex.style.display = out.explica ? "" : "none";
    s.querySelectorAll(".seg[data-solo]").forEach(seg => { seg.style.display = estado[id].vista === seg.dataset.solo ? "" : "none"; });
  }
  document.querySelectorAll("section.sec[data-graf]").forEach(s => {
    const id = s.id; estado[id] = {};
    s.querySelectorAll(".seg").forEach(seg => {
      const clave = seg.dataset.clave;
      if (seg.dataset.multi) {   // varias opciones a la vez (al menos una)
        const lee = () => [...seg.querySelectorAll('[aria-pressed="true"]')].map(b => b.dataset.v);
        estado[id][clave] = lee();
        seg.querySelectorAll("button").forEach(b => b.addEventListener("click", () => {
          const on = b.getAttribute("aria-pressed") === "true";
          if (on && lee().length === 1) return;
          b.setAttribute("aria-pressed", on ? "false" : "true");
          estado[id][clave] = lee(); G.tipHide(); pinta(id);
        }));
        return;
      }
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

  // tabla de huelgas generales (sección 1)
  const GRANDES = { 1988: " (incluye el 14-D)", 1992: " (incluye el 28-M)", 1994: " (incluye el 27-E)", 2002: " (incluye el 20-J)" };
  const tb = document.querySelector("#tabla-generales tbody");
  if (tb) tb.innerHTML = D.generales_tabla.map(r => `<tr class="${r.fuente === "Seguridad Social" ? "ss" : ""}"><td>${r.anio}${r.anio === 2026 ? "*" : ""}</td>` +
    `<td>${r.fuente === "Conflictos" ? r.huelga + (GRANDES[r.anio] || "") : r.huelga}</td><td class="num">${fmt(r.participantes)}</td><td class="num">${fmt(r.jornadas)}</td><td>${r.fuente}</td></tr>`).join("");

  // índice: resalta la sección visible
  const enlaces = [...document.querySelectorAll("nav.indice a")];
  const obs = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) enlaces.forEach(a => a.classList.toggle("activo", a.getAttribute("href") === "#" + e.target.id));
  }), { rootMargin: "-40% 0px -55% 0px" });
  document.querySelectorAll("section.sec").forEach(s => obs.observe(s));
})();
