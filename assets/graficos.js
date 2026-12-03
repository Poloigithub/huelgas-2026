/* Librería mínima de gráficos SVG para la web de huelgas (sin dependencias).
   Tipos: lineas, barras (agrupadas / apiladas / horizontales), calor (mapa de calor).
   Todos dibujan en un contenedor .graf, con tooltip al pasar el ratón, y se pueden descargar como PNG. */
const G = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const C = { rojo: "#e8401a", negro: "#1a1a1a", gris: "#767676", grisc: "#bdbdbd", tinta2: "#555", tinta3: "#767676", rejilla: "#e8e8e8" };

  const fmt = (v, d = 0) => (v == null || Number.isNaN(v)) ? "—" :
    Number(v).toLocaleString("es-ES", { minimumFractionDigits: d, maximumFractionDigits: d });
  const pct = (v, d = 0) => (v == null) ? "—" : fmt(v, d) + " %";

  function el(tag, attrs = {}, padre) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) if (v != null) e.setAttribute(k, v);
    if (padre) padre.appendChild(e);
    return e;
  }
  function texto(padre, x, y, t, attrs = {}) {
    const e = el("text", { x, y, "font-size": 12, fill: C.tinta2, ...attrs }, padre);
    e.textContent = t;
    return e;
  }

  // ---------- tooltip compartido
  let tip;
  function tipShow(html, ev) {
    if (!tip) { tip = document.createElement("div"); tip.className = "tip"; document.body.appendChild(tip); }
    tip.innerHTML = html; tip.style.display = "block";
    const w = tip.offsetWidth, h = tip.offsetHeight;
    let x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + w > window.innerWidth - 8) x = ev.clientX - w - 14;
    if (y + h > window.innerHeight - 8) y = ev.clientY - h - 14;
    tip.style.left = x + "px"; tip.style.top = y + "px";
  }
  function tipHide() { if (tip) tip.style.display = "none"; }
  const filaTip = (color, nombre, valor) =>
    `<div class="fila"><span><i style="background:${color}"></i>${nombre}</span><b>${valor}</b></div>`;

  // ---------- escalas
  function nice(max, n = 5) {
    if (max <= 0) return { max: 1, paso: 0.2 };
    const bruto = max / n, mag = Math.pow(10, Math.floor(Math.log10(bruto)));
    const paso = [1, 2, 2.5, 5, 10].map(m => m * mag).find(p => p >= bruto);
    return { max: Math.ceil(max / paso) * paso, paso };
  }
  const lin = (d0, d1, r0, r1) => v => r0 + (v - d0) / (d1 - d0 || 1) * (r1 - r0);
  // margen izquierdo para etiquetas largas: en pantallas estrechas se recortan con «…» (el nombre completo va en el tooltip)
  function margenEtiquetas(etqs, anchoTotal, preferido, px = 6.6) {
    const necesario = Math.max(...etqs.map(t => t.length)) * px + 14;
    const m = Math.min(preferido || necesario, necesario, anchoTotal * 0.42);
    const maxC = Math.floor((m - 14) / px);
    return { m, corta: t => t.length > maxC ? t.slice(0, Math.max(3, maxC - 1)) + "…" : t };
  }

  function lienzo(cont, alto, m) {
    cont.innerHTML = "";
    const w = Math.max(320, cont.clientWidth || 800);
    const h = alto;
    const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img" }, cont);
    return { svg, w, h, iw: w - m.l - m.r, ih: h - m.t - m.b, m };
  }

  function ejeY(g, L, y, max, paso, f, unidad) {
    for (let v = 0; v <= max + 1e-9; v += paso) {
      const yy = y(v);
      el("line", { x1: 0, x2: L.iw, y1: yy, y2: yy, stroke: C.rejilla }, g);
      texto(g, -8, yy + 4, f(v), { "text-anchor": "end" });
    }
    if (unidad) texto(g, -40, -24, unidad, { "font-size": 12, fill: C.tinta3 });
  }

  // ---------- líneas
  // cfg: {x:[...], series:[{nombre, valores, color, ancho, discontinua, sinMarcas}], f:formato, unidad, min, max,
  //       hitos:[{x, t}], referencias:[{v, t, color}], alto, etiquetas:true}
  function lineas(cont, cfg) {
    const esMovil = (cont.clientWidth || 800) < 560;
    // margen derecho según la etiqueta final más larga (nombre + valor)
    const fTmp = cfg.f || (v => fmt(v));
    const largo = Math.max(...cfg.series.map(s => { const v = [...s.valores].reverse().find(z => z != null); return (s.nombre + ": " + fTmp(v)).length; }));
    const m = { t: 34, r: cfg.etiquetas === false ? 16 : (esMovil ? 70 : Math.min(300, 14 + largo * 6.9)), b: 30, l: 52 };
    const L = lienzo(cont, cfg.alto || 380, m);
    const g = el("g", { transform: `translate(${m.l},${m.t})` }, L.svg);
    const xs = cfg.x;
    const todos = cfg.series.flatMap(s => s.valores).concat((cfg.referencias || []).map(r => r.v)).filter(v => v != null);
    const { max, paso } = nice(cfg.max ?? Math.max(...todos));
    const min = cfg.min ?? 0;
    const x = lin(xs[0], xs[xs.length - 1], 0, L.iw);
    const y = lin(min, max, L.ih, 0);
    const f = cfg.f || (v => fmt(v));
    ejeY(g, L, y, max, paso, f, cfg.unidad);
    // eje x
    const salto = Math.ceil(xs.length / (esMovil ? 5 : 10));
    xs.forEach((v, i) => { if (i % salto === 0 || (i === xs.length - 1 && (xs.length - 1) % salto >= salto / 2)) texto(g, x(v), L.ih + 18, cfg.xEtiqueta ? cfg.xEtiqueta(v) : v, { "text-anchor": "middle" }); });
    el("line", { x1: 0, x2: L.iw, y1: L.ih, y2: L.ih, stroke: "#999" }, g);
    // hitos
    let ultimo = -1e9, nivel = 0;
    (cfg.hitos || []).filter(h => h.x >= xs[0] && h.x <= xs[xs.length - 1]).forEach(h => {
      const xx = x(h.x);
      nivel = (xx - ultimo < 70) ? (nivel + 1) % 2 : 0; ultimo = xx;
      el("line", { x1: xx, x2: xx, y1: -6, y2: L.ih, stroke: "#9a9a9a", "stroke-dasharray": "2,3" }, g);
      if (!esMovil) texto(g, xx + 3, -14 + nivel * 12 + 12, h.t, { "font-size": 10.5, fill: C.tinta3 });
    });
    // referencias horizontales
    (cfg.referencias || []).forEach(r => {
      el("line", { x1: 0, x2: L.iw, y1: y(r.v), y2: y(r.v), stroke: r.color || C.negro, "stroke-dasharray": "5,4", "stroke-width": 1.3 }, g);
      texto(g, 4, y(r.v) - 6, r.t, { "font-size": 12, fill: C.negro });
    });
    // series
    cfg.series.forEach(s => {
      let d = "", pen = false;
      s.valores.forEach((v, i) => {
        if (v == null) { pen = false; return; }
        d += (pen ? "L" : "M") + x(xs[i]).toFixed(1) + "," + y(v).toFixed(1); pen = true;
      });
      el("path", { d, fill: "none", stroke: s.color, "stroke-width": s.ancho || 2.2, "stroke-dasharray": s.discontinua ? "6,4" : null,
        "stroke-linejoin": "round", "stroke-linecap": "round" }, g);
      if (!s.sinMarcas) s.valores.forEach((v, i) => { if (v != null)
        el("circle", { cx: x(xs[i]), cy: y(v), r: 3.2, fill: s.color, stroke: "#fff", "stroke-width": 1.2 }, g); });
    });
    // etiquetas finales sin solapes
    if (cfg.etiquetas !== false) {
      const fin = cfg.series.map(s => {
        let i = s.valores.length - 1; while (i >= 0 && s.valores[i] == null) i--;
        return { s, i, yy: y(s.valores[i]) };
      }).filter(o => o.i >= 0).sort((a, b) => a.yy - b.yy);
      let prev = -1e9;
      fin.forEach(o => {
        const yy = Math.max(o.yy, prev + 15); prev = yy;
        texto(g, x(xs[o.i]) + 8, yy + 4, esMovil ? f(o.s.valores[o.i]) : `${o.s.nombre}: ${f(o.s.valores[o.i])}`,
          { fill: o.s.color === C.grisc ? C.tinta2 : o.s.color, "font-weight": 600, "font-size": 12 });
      });
    }
    // capa de interacción: cruz + tooltip
    const capa = el("rect", { x: 0, y: 0, width: L.iw, height: L.ih, fill: "transparent" }, g);
    const cruz = el("line", { y1: 0, y2: L.ih, stroke: "#888", "stroke-width": 1, visibility: "hidden" }, g);
    capa.addEventListener("mousemove", ev => {
      const r = capa.getBoundingClientRect();
      const px = (ev.clientX - r.left) / r.width * L.iw;
      let i = 0, best = 1e9;
      xs.forEach((v, k) => { const dd = Math.abs(x(v) - px); if (dd < best) { best = dd; i = k; } });
      cruz.setAttribute("x1", x(xs[i])); cruz.setAttribute("x2", x(xs[i])); cruz.setAttribute("visibility", "visible");
      const filas = cfg.series.filter(s => s.valores[i] != null).map(s => filaTip(s.color, s.nombre, f(s.valores[i]))).join("");
      tipShow(`<b>${cfg.xEtiqueta ? cfg.xEtiqueta(xs[i]) : xs[i]}</b>${filas}${cfg.notaTip ? cfg.notaTip(i) : ""}`, ev);
    });
    capa.addEventListener("mouseleave", () => { cruz.setAttribute("visibility", "hidden"); tipHide(); });
    return L.svg;
  }

  // ---------- barras verticales (agrupadas o apiladas)
  // cfg: {categorias, series:[{nombre, valores, color}], apiladas, f, unidad, max, etiquetas:'total'|'todas'|false, hitos, alto, resaltar:[idx]}
  function barras(cont, cfg) {
    const m = { t: 34, r: 16, b: cfg.grupos ? 54 : 34, l: 56 };
    const L = lienzo(cont, cfg.alto || 380, m);
    const g = el("g", { transform: `translate(${m.l},${m.t})` }, L.svg);
    const n = cfg.categorias.length, ns = cfg.series.length;
    const totales = cfg.categorias.map((_, i) => cfg.series.reduce((a, s) => a + (s.valores[i] || 0), 0));
    const maxV = cfg.max ?? (cfg.apiladas ? Math.max(...totales) : Math.max(...cfg.series.flatMap(s => s.valores.filter(v => v != null))));
    const { max, paso } = nice(maxV);
    const y = lin(0, max, L.ih, 0);
    const f = cfg.f || (v => fmt(v));
    ejeY(g, L, y, max, paso, f, cfg.unidad);
    const banda = L.iw / n, anchoB = cfg.apiladas ? banda * 0.72 : banda * 0.8 / ns;
    const esMovil = L.w < 560;
    // bandas de fondo (p. ej., gobiernos): {x0, x1 (años decimales), t, color}
    const xDec = v => { const c0 = +cfg.categorias[0], cn = +cfg.categorias[n - 1];
      if (v <= c0) return 0; if (v >= cn + 1) return L.iw; return (v - c0) * banda; };
    (cfg.bandas || []).forEach((bd, k) => {
      const x0 = xDec(bd.x0), x1 = xDec(bd.x1 ?? 1e9); if (x1 - x0 < 1) return;
      el("rect", { x: x0, y: -22, width: x1 - x0, height: L.ih + 22, fill: bd.color || (k % 2 ? "#f4f4f4" : "#fafafa") }, g);
      if (k) el("line", { x1: x0, x2: x0, y1: -22, y2: L.ih, stroke: "#c8c8c8", "stroke-width": 1 }, g);
      const cabe = t => t && t.length * (esMovil ? 6.2 : 6.8) + 8 < x1 - x0;
      const etq = cabe(bd.t) ? bd.t : (cabe(bd.corto) ? bd.corto : "");
      if (etq) texto(g, x0 + 4, -9, etq, { "font-size": esMovil ? 10 : 11, fill: bd.colorTexto || C.tinta2, "font-weight": 600 });
    });
    const salto = Math.ceil(n / (esMovil ? 6 : 16));
    cfg.categorias.forEach((c, i) => {
      if (cfg.todasEtiquetas || i % salto === 0 || (i === n - 1 && (n - 1) % salto >= salto / 2)) texto(g, banda * i + banda / 2, L.ih + 18, cfg.xEtiqueta ? cfg.xEtiqueta(c, banda) : c, { "text-anchor": "middle", "font-size": banda < 40 ? 10 : null });
      let base = 0;
      cfg.series.forEach((s, k) => {
        const v = s.valores[i]; if (v == null) return;
        const x0 = cfg.apiladas ? banda * i + (banda - anchoB) / 2 : banda * i + banda * 0.1 + k * anchoB;
        const y0 = cfg.apiladas ? y(base + v) : y(v), hh = cfg.apiladas ? y(base) - y(base + v) : L.ih - y(v);
        const col = (cfg.resaltar && cfg.resaltar.includes(i) && s.colorResalte) ? s.colorResalte : s.color;
        const r = el("rect", { x: x0 + 0.5, y: y0, width: Math.max(1, anchoB - 1.5), height: Math.max(0, hh), fill: col, rx: 1.5 }, g);
        r.addEventListener("mousemove", ev => {
          const filas = cfg.series.filter(ss => ss.valores[i] != null).map(ss => filaTip(ss.color, ss.nombre, f(ss.valores[i]))).join("");
          tipShow(`<b>${cfg.xEtiqueta ? cfg.xEtiqueta(c) : c}</b>${filas}${cfg.apiladas && ns > 1 ? filaTip("transparent", "Total", f(totales[i])) : ""}${cfg.notaTip ? cfg.notaTip(i) : ""}`, ev);
        });
        r.addEventListener("mouseleave", tipHide);
        if (cfg.etiquetas === "todas" && hh > 14) texto(g, x0 + anchoB / 2, y0 + hh / 2 + 4, anchoB < 30 ? fmt(v) : f(v), { "text-anchor": "middle", fill: "#fff", "font-size": anchoB < 30 ? 10 : 11 });
        if (!cfg.apiladas && cfg.etiquetas === "total") texto(g, x0 + anchoB / 2, y0 - 4, f(v), { "text-anchor": "middle", "font-size": 11, fill: s.color === C.grisc ? C.tinta2 : s.color });
        base += v;
      });
      if (cfg.apiladas && cfg.etiquetas === "total" && !esMovil) texto(g, banda * i + banda / 2, y(totales[i]) - 5, f(totales[i]), { "text-anchor": "middle", "font-size": 10.5 });
    });
    el("line", { x1: 0, x2: L.iw, y1: L.ih, y2: L.ih, stroke: "#999" }, g);
    // segunda fila de etiquetas: grupos de barras (p. ej., periodos)
    (cfg.grupos || []).forEach(gr => texto(g, banda * (gr.i0 + gr.i1 + 1) / 2, L.ih + 40, gr.t,
      { "text-anchor": "middle", "font-size": esMovil ? 11 : 13, "font-weight": 700, fill: C.negro }));
    let ultimoX = -1e9, nivel = 0;
    (cfg.hitos || []).forEach(h => {
      const i = cfg.categorias.findIndex(c => +c >= Math.floor(h.x)); if (i < 0) return;
      const xx = banda * i + (h.x - Math.floor(h.x)) * banda;
      nivel = (xx - ultimoX < 95) ? (nivel + 1) % 2 : 0; ultimoX = xx;   // escalona etiquetas próximas
      el("line", { x1: xx, x2: xx, y1: -18 + nivel * 12, y2: L.ih, stroke: "#9a9a9a", "stroke-dasharray": "2,3" }, g);
      if (!esMovil) {
        const t = texto(g, xx + 3, -10 + nivel * 12, h.t, { "font-size": 10.5, fill: C.tinta3 });
        t.setAttribute("paint-order", "stroke"); t.setAttribute("stroke", "#fff"); t.setAttribute("stroke-width", 3);
      }
    });
    return L.svg;
  }

  // ---------- barras horizontales (una o dos series), con etiquetas
  // cfg: {etiquetas:[...], series:[{nombre, valores, color}], f, max, ref:{v,t}, colores:[...] (por barra, opcional), alto}
  function hbarras(cont, cfg) {
    const esMovil = (cont.clientWidth || 800) < 560;
    const ns = cfg.series.length, n = cfg.etiquetas.length;
    const altoFila = ns > 1 ? 34 : 22;
    const ME = margenEtiquetas(cfg.etiquetas, cont.clientWidth || 800, cfg.margenIzq, esMovil ? 6 : 6.6);
    const m = { t: 10, r: 56, b: 26, l: ME.m };
    const L = lienzo(cont, m.t + m.b + n * altoFila, m);
    const g = el("g", { transform: `translate(${m.l},${m.t})` }, L.svg);
    const maxV = cfg.max ?? Math.max(...cfg.series.flatMap(s => s.valores.filter(v => v != null)), cfg.ref ? cfg.ref.v : 0);
    const { max, paso } = nice(maxV);
    const x = lin(0, max, 0, L.iw);
    const f = cfg.f || (v => fmt(v));
    const fEje = cfg.fEje || f;
    for (let v = 0; v <= max + 1e-9; v += paso) {
      el("line", { x1: x(v), x2: x(v), y1: 0, y2: L.ih, stroke: C.rejilla }, g);
      texto(g, x(v), L.ih + 16, fEje(v), { "text-anchor": "middle", "font-size": 11 });
    }
    cfg.etiquetas.forEach((et, i) => {
      const y0 = i * altoFila;
      const t = texto(g, -8, y0 + altoFila / 2 + 4, ME.corta(et), { "text-anchor": "end", fill: C.negro, "font-size": esMovil ? 11 : 12.5 });
      cfg.series.forEach((s, k) => {
        const v = s.valores[i]; if (v == null) return;
        const hb = (altoFila - 8) / ns, yy = y0 + 4 + k * hb;
        const col = cfg.colores ? cfg.colores[i] : s.color;
        const r = el("rect", { x: 0, y: yy, width: Math.max(1, x(v)), height: hb - 2, fill: col, rx: 1.5 }, g);
        texto(g, x(v) + 5, yy + hb / 2 + 3, f(v), { "font-size": 11.5, fill: k === 0 ? C.negro : C.tinta2, "font-weight": k === 0 ? 600 : 400 });
        r.addEventListener("mousemove", ev => tipShow(`<b>${et}</b>` + cfg.series.map(ss => filaTip(ss.color, ss.nombre, f(ss.valores[i]))).join(""), ev));
        r.addEventListener("mouseleave", tipHide);
      });
    });
    if (cfg.ref) {
      el("line", { x1: x(cfg.ref.v), x2: x(cfg.ref.v), y1: -4, y2: L.ih, stroke: C.negro, "stroke-dasharray": "5,4" }, g);
      texto(g, x(cfg.ref.v) + 4, L.ih - 4, cfg.ref.t, { "font-size": 11.5, fill: C.negro });
    }
    return L.svg;
  }

  // ---------- mapa de calor
  // cfg: {filas, columnas, valores:[[..]], vmax, f, alto}
  function calor(cont, cfg) {
    const esMovil = (cont.clientWidth || 800) < 560;
    const altoFila = 26;
    const ME = margenEtiquetas(cfg.filas, cont.clientWidth || 800, 260, esMovil ? 6 : 6.6);
    const m = { t: 30, r: 8, b: 8, l: ME.m };
    const L = lienzo(cont, m.t + m.b + cfg.filas.length * altoFila, m);
    const g = el("g", { transform: `translate(${m.l},${m.t})` }, L.svg);
    const cw = L.iw / cfg.columnas.length;
    const f = cfg.f || (v => fmt(v));
    const escala = v => {   // blanco -> bermellón -> granate
      const t = Math.max(0, Math.min(1, v / cfg.vmax));
      const c0 = [255, 255, 255], c1 = [232, 64, 26], c2 = [140, 35, 13];
      const [a, b, u] = t < 0.7 ? [c0, c1, t / 0.7] : [c1, c2, (t - 0.7) / 0.3];
      return `rgb(${a.map((x, i) => Math.round(x + (b[i] - x) * u)).join(",")})`;
    };
    cfg.columnas.forEach((c, j) => texto(g, cw * j + cw / 2, -10, c, { "text-anchor": "middle", "font-size": esMovil ? 10 : 12, fill: C.negro }));
    cfg.filas.forEach((fi, i) => {
      texto(g, -8, i * altoFila + altoFila / 2 + 4, ME.corta(fi), { "text-anchor": "end", fill: C.negro, "font-size": esMovil ? 11 : 12.5 });
      cfg.columnas.forEach((c, j) => {
        const v = cfg.valores[i][j];
        const r = el("rect", { x: cw * j + 1, y: i * altoFila + 1, width: cw - 2, height: altoFila - 2, fill: v == null ? "#f3f3f3" : escala(v) }, g);
        if (v != null) {
          texto(g, cw * j + cw / 2, i * altoFila + altoFila / 2 + 4, f(v), { "text-anchor": "middle", "font-size": esMovil ? 10 : 11.5,
            fill: v / cfg.vmax > 0.55 ? "#fff" : C.negro });
          r.addEventListener("mousemove", ev => tipShow(`<b>${fi}</b>${filaTip(escala(v), c, f(v))}`, ev));
          r.addEventListener("mouseleave", tipHide);
        }
      });
    });
    return L.svg;
  }

  // ---------- leyenda HTML
  function leyenda(cont, items) {
    cont.innerHTML = items.map(it =>
      `<span><i class="${it.linea ? "linea" : ""} ${it.disc ? "disc" : ""}" style="background:${it.color};color:${it.color}"></i>${it.nombre}</span>`).join("");
  }

  // ---------- descarga / copia como PNG (con titular y fuente)
  function aPNG(svg, titulo, fuente) {
    return new Promise(res => {
      const w = svg.viewBox.baseVal.width, h = svg.viewBox.baseVal.height, esc = 2;
      const cab = 80, pie = 46;
      const clon = svg.cloneNode(true);
      clon.setAttribute("xmlns", NS);
      clon.querySelectorAll("text").forEach(t => t.setAttribute("font-family", "Helvetica, Arial, sans-serif"));
      const datos = new XMLSerializer().serializeToString(clon);
      const img = new Image();
      img.onload = () => {
        const cv = document.createElement("canvas");
        cv.width = (w + 40) * esc; cv.height = (h + cab + pie) * esc;
        const cx = cv.getContext("2d"); cx.scale(esc, esc);
        cx.fillStyle = "#fff"; cx.fillRect(0, 0, w + 40, h + cab + pie);
        cx.fillStyle = "#e8401a"; cx.fillRect(20, 14, 40, 4);
        cx.fillStyle = "#1a1a1a"; cx.font = "bold 19px Helvetica, Arial, sans-serif";
        partir(cx, titulo, w).slice(0, 2).forEach((l, i) => cx.fillText(l, 20, 42 + i * 22));
        cx.drawImage(img, 20, cab, w, h);
        cx.fillStyle = "#767676"; cx.font = "11px Helvetica, Arial, sans-serif";
        partir(cx, fuente + " · @poloi", w).slice(0, 3).forEach((l, i) => cx.fillText(l, 20, h + cab + 16 + i * 14));
        cv.toBlob(res, "image/png");
      };
      img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(datos);
    });
  }
  function partir(cx, t, ancho) {
    const pal = t.split(" "), out = []; let l = "";
    pal.forEach(p => { const n = l ? l + " " + p : p; if (cx.measureText(n).width > ancho) { out.push(l); l = p; } else l = n; });
    if (l) out.push(l);
    return out;
  }
  async function descargar(svg, nombre, titulo, fuente) {
    const blob = await aPNG(svg, titulo, fuente);
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = nombre + ".png"; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }
  async function copiar(svg, titulo, fuente) {
    const blob = await aPNG(svg, titulo, fuente);
    await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
  }

  return { C, fmt, pct, lineas, barras, hbarras, calor, leyenda, descargar, copiar, tipHide };
})();
