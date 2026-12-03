# Bitácora del proyecto

Registro de cómo se ha hecho este análisis: qué se pidió, qué se hizo, qué problemas aparecieron y cómo se resolvieron. Elaborado por @poloi con Claude Opus 5.5. Fechas en formato ISO.

## 2026-12-01 · Descarga e inventario

- **Encargo inicial**: analizar la Estadística de Huelgas y Cierres Patronales del MITES, ver quién hace huelga y cómo ha cambiado, con todo el histórico disponible, y entregar un informe en Markdown y una presentación en PDF, con una sección fija para Castellón.
- **Descarga** de las 26 monografías (2000–2025), los 18 ficheros mensuales de 2026 y las cuatro notas metodológicas. El servidor no envía el certificado intermedio de la FNMT: se añadió a un *bundle* propio sin desactivar la verificación TLS.
- **Inventario** de las 1.408 hojas. Se identificaron cuatro épocas de formato y hasta qué año llega cada variable.
- **Datos anteriores a 2000**: el anuario solo enlaza ediciones desde 2001, pero el banco de series del Ministerio tiene huelgas, participantes y jornadas **desde 1982**, y un fichero por sectores y ramas de 1986 a 2008.
- **Hallazgos del inventario**:
  - La afirmación «conflictos no incluye huelgas generales» no es exacta: las incluye como categoría aparte en 2000–2013 (la de 2002 suma 4,26 millones de participantes), salvo el 29-S de 2010 y el 29-M y el 14-N de 2012; desde 2017 las excluye junto con las huelgas de sector estatales.
  - CGT y CIG solo se publican por separado desde 2014.
  - El perfil por sexo, edad y nacionalidad aparece en las monografías desde 2022, pero las publicaciones de diciembre lo tienen desde 2019.
  - La columna TOTAL de la hoja HUE-SS-8 tiene enero y febrero intercambiados.

## 2026-12-01 · Extracción y validación

- Extractor que localiza columnas por el texto de la cabecera y filas por su etiqueta normalizada, válido para todas las épocas.
- **Cifras de control**: todas las facilitadas cuadran (jornadas de la Seguridad Social 2012–2026, conflictos de 2025, convocantes, perfil de 2025 y 2026, Castellón), salvo un redondeo: ELA convoca el 12,35 % de las huelgas de 2025 (12,3 %, no 12,4 %).
- **Errores encontrados y corregidos**:
  - Una expresión regular no reconocía la fila «Huelga general» (exigía «generales»): los controles de coherencia (sectores + generales = total) lo detectaron.
  - En 2009 dos filas de los cuadros no tienen etiqueta («1 día» y «centros de una empresa»): se toman por su posición y queda anotado.
  - Las etiquetas de los mensuales de afiliados están en la segunda columna, no en la primera.
  - El banco de series da 657 huelgas en 2024 frente a las 707 de las monografías: se usa solo para 1982–1999.
- **Decisión**: sanidad = divisiones 86–88 (sanidad, residencias y servicios sociales), que es como se obtiene el 19 % de 2026 y lo que cubre la rama equivalente de la CNAE-93.

## 2026-12-01 · Gráficos, informe y presentación

- 26 gráficos con matplotlib (blanco, negro y bermellón #e8401a), informe en Markdown y presentación de 25 diapositivas 16:9. En el equipo no había Chrome ni Playwright, así que el PDF se generó con matplotlib, sin instalar navegadores.
- **Cada titular se contrastó con los datos.** Varios decían más de lo que mostraban los datos y se corrigieron (por ejemplo, «2026 es el año con más participantes» era falso con las huelgas generales incluidas: 2019 tiene más; con solo las ordinarias sí es cierto).
- Se retiraron del texto atribuciones de causas que los datos no permiten confirmar (qué huelga explica cada pico).

## 2026-12-01 · Perfil de quien hace huelga

- La estadística **no recoge la profesión**: se comprobó en las notas metodológicas. Como aproximación se usa la actividad de la empresa por división, en 16 grupos.
- 2018 se deduce de las variaciones interanuales de diciembre de 2019 (el total cuadra exactamente).
- Perfil tipo, sobrerrepresentación y propensión por grupo (con las tasas oficiales de 2026).
- Jóvenes por sexo con las publicaciones de diciembre de 2022 a 2025, que tienen el cruce de sexo por edad. Hallazgo: el exceso de mujeres entre los huelguistas jóvenes viene del tramo de 25 a 29 años; entre los de 16 a 24, el peso femenino es menor.

## 2026-12-02 · Mejoras: tasas, serie larga, periodos e hitos

- **Tasas con afiliación** (banco de series, estadística 60). El denominador (afiliados por cuenta ajena, media de datos a último día de mes) reproduce las tasas oficiales de 2026 con menos de un 0,1 % de diferencia.
- **Errores encontrados y corregidos**:
  - En el CSV de territorio de la Seguridad Social, 2019–2021, se había tomado la columna de variación en lugar de la de jornadas (salían jornadas negativas). No afectaba a lo publicado hasta entonces.
  - Las jornadas por división de las publicaciones de diciembre de 2019–2021 vienen mes a mes, sin columna acumulada: hay que sumar los doce meses.
  - En el fichero CNAE-93, la fila de diciembre de 2005 de la hoja de ramas está etiquetada como 2006: el año se asigna contando los meses.
- **Serie larga por sectores desde 1986**: coincide exactamente con las monografías en 2000–2008.
- **Gráficos por periodos** para las series más volátiles.
- **Hitos del BOE**: al verificarlos uno a uno, dos identificadores supuestos eran de otras normas; se corrigieron (el del Real Decreto-ley 5/2002 es BOE-A-2002-10097).

## 2026-12-02 · Web

- Web estática de una sola página inspirada en el formato de análisis interactivos: índice fijo, 12 secciones numeradas, botones para cambiar la vista, cifras destacadas, descarga y copia de cada gráfico como imagen, metodología, fuentes y nota de autoría.
- Gráficos SVG con una librería propia mínima (`assets/graficos.js`), sin dependencias externas. Tooltips en todos los gráficos.
- **Todos los titulares que cambian con la vista se calculan desde los datos** (`data/huelgas.json`), para que nunca digan algo distinto de lo que muestra el gráfico.
- Revisión en navegador: se pulsaron todos los botones (48 vistas) comprobando que no hay errores ni titulares vacíos, y se revisó la versión móvil (etiquetas largas recortadas con el nombre completo en el tooltip, hitos sin texto en pantallas estrechas).
- Reproducibilidad: `analisis/ejecutar_todo.sh` descarga y regenera todo desde cero.
- Firma: **@poloi**.

## 2026-12-02 · ¿Crece el sector o cambia quién hace huelga?

- **Pregunta**: ¿el paso de la huelga a los servicios se debe a que ha crecido su empleo o a que ha cambiado quién hace huelga?
- **Denominador**: afiliación por sector del banco de series. La serie actual empieza en 1995; para 1986–1994 se usa la hoja AFI-2 del fichero CNAE-93 (mismo régimen, por rama, desde 1985).
- **Error encontrado y corregido**: el primer contraste en los años de solape daba diferencias del 4–10 % porque varias ramas estaban mal asignadas («Construcción de maquinaria» a construcción; venta de vehículos y alquiler a industria; agua a servicios). Corregido, las diferencias bajan a menos del 2 % en industria y servicios.
- **Resultado**: 28 de los 36 puntos que ganan los servicios entre los huelguistas se deben al empleo. Las tasas caen casi igual en industria y servicios, y la industria sigue haciendo el doble de huelga por afiliado. Pero con la Seguridad Social (2012–2025), que incluye las huelgas de sector estatales, los servicios casi alcanzan a la industria en 2021–2025.
- **Corrección de redacción**: se limitó a 2012–2020 la frase «algo que no ocurría antes», porque en conflictos de 1996–2000 la ratio industria/servicios también estaba cerca de 1.
- Nuevo gráfico (g40), sección 3.1 del informe y dos vistas nuevas en la sección 7 de la web.

## 2026-12-02 · Barras apiladas para explicar la descomposición

- **Petición**: el gráfico de líneas de la descomposición (g40) no se entendía; se pidió algo como barras apiladas.
- **Nuevo gráfico (g41)** y nueva vista en la web: para cuatro periodos, tres barras que suman 100 %: *Empleo* (reparto de los afiliados), *Esperado* (reparto de los huelguistas si cada sector mantuviera su tasa de 1986–1990) y *Real*. Si «Esperado» y «Real» se parecen, el cambio lo explica el empleo.
- Ejemplo numérico paso a paso en el informe (sección 3.1), en la web y en la metodología. La diapositiva de sectores usa ahora g41.
- En pantallas estrechas las etiquetas se abrevian (Emp., Esp., Real) y los porcentajes dentro de las barras se muestran sin el símbolo para que quepan.

## 2026-12-03 · Cambios pedidos en la web

- Título sin años.
- Sección 1: fondo con los gobiernos en lugar de las normas del BOE, que pasan a ser una opción. Capa aparte con las huelgas generales que la estadística de conflictos no recoge, tomadas de la Seguridad Social, y tabla con la participación en todas las huelgas generales.
- Al sumar las generales, el titular de jornadas («desde 2005 ningún año llega a 1,6 millones») dejaba de ser cierto: 2012 sube a 2,9 millones con el 29-M y el 14-N. Ahora el titular se calcula y cambia con el botón.
- **Detalle encontrado**: en la Seguridad Social, la fila «TOTAL» de huelgas generales de cada año es menor que la suma de sus convocatorias, porque cuenta a cada persona una sola vez. Para la capa se suman las convocatorias.
- Sección 4: explicación de la línea discontinua (referencia de afiliados de 2026).
- Sección 5: se comprobó que no hay afiliación por sexo y edad en tramos más finos que 25–54; se añade la vista con las tasas oficiales de 2026 por tramos de cinco años.
- Sección 7: recorrido en cuatro pasos, con un gráfico nuevo de cómo ha cambiado el empleo por sectores (1986–2025) y una explicación de cada vista.
- Sección 8: comparación de varios convocantes a la vez, con medida y media de tres años.
- Sección 11: el salto de 2026 se atribuye, por las fechas, a la huelga indefinida de la educación pública valenciana. Comparación con Valencia y Alicante y acumulado mes a mes.
