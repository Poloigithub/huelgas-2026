# Metodología

Este documento explica de dónde salen los datos, cómo se han tratado y qué límites tienen. Todo lo que se describe está implementado en `analisis/scripts/` y se puede reproducir con `analisis/ejecutar_todo.sh`.

## 1. Fuentes

### 1.1. Estadística de Huelgas y Cierres Patronales (MITES)

Página índice: <https://www.mites.gob.es/es/estadisticas/condiciones_trabajo_relac_laborales/HUE/welcome.htm>

La estadística tiene **dos operaciones distintas** que no deben mezclarse:

| | Conflictos desarrollados | Afiliados a la Seguridad Social en huelga |
|---|---|---|
| Quién informa | Autoridades laborales, al comunicarse la huelga | Registros de cotización: personas que dejan de cotizar por estar en huelga |
| Unidad | Huelga (con sus participantes y jornadas) | Persona afiliada en huelga |
| Huelgas generales | Como categoría aparte en 2000–2013, salvo el 29-S de 2010 y el 29-M y el 14-N de 2012. Excluidas desde 2017, igual que las huelgas de sector de ámbito estatal | Incluidas y desglosadas por convocatoria |
| Variables | Ámbito (empresa/sector, público/privado, territorial), motivación, convocantes, tamaño, duración, resultado, sector y división, comunidad y provincia | Sexo, edad, nacionalidad, tipo de contrato, ámbito, actividad (sector, sección, división), comunidad y provincia de cotización |
| Cobertura | Desde 1982 (totales) y 2000 (detalle) hasta agosto de 2026 | Desde 2012 hasta octubre de 2026 |

Ficheros usados:

- **Monografías anuales**: `hue_monografica_AAAA.xlsx` (2000–2011) y `.xls` (2012–2025).
- **Mensuales de 2026**: conflictos `hue_MM_26.xls` (enero–agosto) y afiliados `hue_SS_MM_26.xls` (enero–octubre). Se usa siempre el último: `hue_08_26.xls` y `hue_SS_10_26.xls`.
- **Publicaciones de diciembre de afiliados**, `hue_SS_12_AA.xls` (2019–2025): son las únicas que traen, para esos años, el cruce de sexo por edad, el contrato con seis categorías, las jornadas por división y la comunidad (las monografías solo publican totales por sexo y empiezan en 2022).
- **Notas metodológicas** oficiales (conflictos, afiliados, diferencias entre ambas y nota sobre la CNAE 2025).

### 1.2. Banco de series del MITES

<https://expinterweb.mites.gob.es/series/>

- **Huelgas (estadística 32)**: huelgas, participantes y jornadas por tipo de huelga, acumulado a diciembre, **1982–2025**. Huelgas generales separadas desde 1986.
- **Fichero «Series CNAE-93» (32.xls)**: participantes y jornadas mensuales por sector y por 45 ramas de actividad, **1986–2008**.
- **Afiliación (estadística 60)**: afiliados a último día de cada mes por régimen, por sexo y edad, por provincia y por división de actividad. Es el **denominador** de las tasas. El servidor limita cada consulta a 150 columnas, por eso provincia y división se piden régimen a régimen.

### 1.3. BOE

Las fechas de las normas que se marcan como hitos se han verificado en <https://www.boe.es> (ver `analisis/series/27_hitos_boe.csv`): Ley 11/1994, Real Decreto-ley 5/2002, Ley 35/2010, Real Decreto-ley 3/2012, Real Decreto-ley 20/2012, Real Decreto 463/2020 y Real Decreto-ley 32/2021.

### 1.4. Nota técnica sobre la descarga

El servidor de mites.gob.es no envía el certificado intermedio de la FNMT («AC Componentes Informáticos»). `scripts/preparar_certificados.sh` lo descarga, lo convierte de DER a PEM y lo añade a un *bundle* de certificados raíz. La verificación TLS no se desactiva en ningún momento.

## 2. Disponibilidad por variable

| Variable | Fuente | Desde | Hasta |
|---|---|---|---|
| Huelgas, participantes y jornadas | Conflictos (banco de series) | 1982 | ago 2026 |
| Sector y rama (serie larga) | Conflictos (fichero CNAE-93) | 1986 | 2008 |
| Ámbito, sector institucional, motivación, sector y división, comunidad y provincia | Conflictos | 2000 | ago 2026 |
| Convocantes | Conflictos | 2000 (CGT y CIG desde 2014) | 2025 |
| Duración, tamaño y resultado | Conflictos | 2000 | 2025 |
| Tipo de contrato (3 categorías) y gran sector | Seguridad Social | 2012 | oct 2026 |
| Sexo, edad, nacionalidad, contrato (6 categorías), división | Seguridad Social | 2019 (2018 deducido) | oct 2026 |
| Comunidad autónoma | Seguridad Social | 2019 | oct 2026 |
| Provincia | Seguridad Social | 2022 | oct 2026 |
| Tasas por 1.000 afiliados (oficiales) | Seguridad Social | 2026 | oct 2026 |
| Tasas por grupo (cálculo propio) | Seguridad Social + afiliación | 2012 | oct 2026 |
| Tasas por gran sector (cálculo propio) | Conflictos + afiliación | 1986 | 2025 |

No hay datos descargables anteriores a 1982. **Ninguna de las dos estadísticas recoge la ocupación o profesión.**

## 3. Proceso

1. **Descarga** (`descargar.sh`, `descargar_extra.py`).
2. **Inventario** (`inventario.py`): lista todas las hojas de cada fichero (1.408 en total). Hay cuatro épocas de formato: 2000–2013 (cuadros I.x y II.x), 2014–2021 (HUE-I.x a HUE-III.x), 2022–2025 (se añaden las hojas HUE-SS) y 2026 (mensuales con CNAE 2025).
3. **Extracción** (`extraer.py`, `extraer_perfil.py`, `extraer_sexo.py`, `extraer_cnae93.py`). Las columnas se localizan **por el texto de la cabecera** («HUELGAS», «PARTICIPANTES», «JORNADAS»; y «Acumulado» en los mensuales) y las filas **por su etiqueta**, normalizada (sin acentos, sin puntos de relleno ni llamadas a notas). Así el mismo código sirve para los 26 años, aunque el orden de las columnas cambie.
4. **Tasas** (`tasas.py`): ver apartado 5.
5. **Validación** (`validar.py`): ver apartado 6.
6. **Indicadores, gráficos, informe y presentación** (`indicadores.py`, `graficos*.py`, `informe.py`, `presentacion.py`).
7. **Datos de la web** (`datos_web.py` → `data/huelgas.json`).

## 4. Definiciones y decisiones

- **Participantes**: personas que participan en una huelga. Quien participa en dos huelgas cuenta dos veces; por eso en las tasas se habla de **participaciones**.
- **Jornadas no trabajadas**: suma de los días de huelga de todos los participantes.
- **Huelgas ordinarias**: todas menos las generales. En conflictos de 2000–2013 se restan las huelgas generales (fila «Huelga general» del cuadro sectorial) para que los porcentajes sean comparables con los años en que ya no se incluyen.
- **Grupos de actividad** (aproximación a la profesión), por división CNAE-2009/2025: educación 85; sanidad 86; residencias y servicios sociales 87–88; Administración pública 84; transporte, logística y correos 49–53; metal y vehículos 24–30 y 33; otra industria y energía 05–23, 31–32 y 35–39; construcción 41–43; comercio 45–47; hostelería 55–56; información, telecomunicaciones y medios 58–63; finanzas y seguros 64–66; actividades profesionales e inmobiliarias 68–75; limpieza, seguridad y servicios a empresas 77–82; cultura, deporte y otros servicios 90–99; agrario 01–03.
- **Empalme de clasificaciones.** En 2026 las secciones de la CNAE 2025 cambian de letra (la educación pasa de P a Q y la sanidad de Q a R), pero las **divisiones conservan su número**, así que se empalma por división. Para 1986–2008 (CNAE-93) se usan las ramas equivalentes: educación; actividades sanitarias, veterinarias y servicios sociales (equivale a 86–88); Administración pública; de metalurgia a otro material de transporte (≈ metal y vehículos); transporte terrestre, marítimo, aéreo y actividades anexas (≈ transporte). Las dos últimas equivalencias son aproximadas.
- **2018 deducido.** El fichero de diciembre de 2019 publica, para cada categoría, el valor de 2019 y la variación sobre 2018. Restando se obtiene 2018. El total resultante (517.237 participantes) coincide exactamente con la suma de huelgas ordinarias y generales de 2018 en HUE-SS-E1 y E2.
- **Peso de cada grupo entre los afiliados en 2026**: la hoja HUE-SS-5 da jornadas y jornadas por 1.000 afiliados de cada grupo; los afiliados se deducen como jornadas ÷ tasa × 1.000.
- **Índice de representación** = % del grupo entre quienes hacen huelga ÷ % entre los afiliados.
- **Edad media estimada** con el punto medio de cada tramo de cinco años (65 y más = 67).
- **Periodos.** En las series muy volátiles (un solo conflicto grande puede mover el reparto de un año) se suman los participantes de varios años y se calcula el porcentaje sobre el total del periodo.
- **Revisiones.** Las cifras cambian en cada publicación. Se usa siempre la versión más reciente: para la Seguridad Social, `hue_SS_10_26.xls`. El banco de series no está actualizado para 2023–2024 (da 657 huelgas en 2024 frente a las 707 de las monografías), por lo que solo se usa para 1982–1999.

## 5. Tasas de huelga

La estadística solo publica tasas por 1.000 afiliados para 2026. Para el resto de años:

**tasa = jornadas (o participaciones) del grupo ÷ afiliados del grupo × 1.000 (o × 100)**

- **Denominador**: afiliados por cuenta ajena = Régimen General y Minería del Carbón + Sistema Especial Agrario (cuenta ajena) + Sistema Especial de Empleados del Hogar (cuenta ajena) + Régimen del Mar (cuenta ajena). En el cruce por sexo y edad, el Mar entra completo (la cuenta propia son unas 11.500 personas). Es la población que cubre la estadística de afiliados en huelga (Régimen General, Mar por cuenta ajena y Minería del Carbón).
- **Media anual** de los datos a último día de cada mes; en 2026, de enero a octubre, igual que el numerador.
- **Calibración** contra las tasas oficiales de 2026 (HUE-SS-5):

| Grupo | Tasa calculada | Tasa oficial | Diferencia |
|---|---:|---:|---:|
| Total | 77,53 | 77,53 | 0,00 % |
| Hombres | 67,39 | 67,45 | −0,09 % |
| Mujeres | 87,94 | 87,97 | −0,04 % |
| Castellón | 188,92 | 188,92 | 0,00 % |
| Álava | 382,39 | 382,39 | 0,00 % |
| Gipuzkoa | 251,02 | 251,02 | 0,00 % |
| Valencia | 126,63 | 126,63 | 0,00 % |
| País Vasco | 221,45 | 221,45 | 0,00 % |
| Madrid | 53,14 | 53,14 | 0,00 % |

Como el denominador reproduce el oficial, las tasas de 2012–2025 son comparables con las de 2026.

- **Límites**: la afiliación por edad solo existe en tramos de 16–19, 20–24, 25–54 y 55 y más (por eso las tasas de jóvenes son de 16 a 24 años); la afiliación por división solo incluye el Régimen General y Minería del Carbón y el Mar (por eso no se calcula la tasa del grupo agrario). Las tasas por actividad de 2026 son las oficiales de HUE-SS-6, agregadas por grupo.

## 5 bis. ¿Crece el sector o cambia quién hace huelga?

Para saber si el paso de la huelga de la industria a los servicios se debe al crecimiento del empleo en los servicios o a un cambio en quién hace huelga, se calcula la **tasa de huelga de cada gran sector** y se **descompone** el peso de los servicios entre los huelguistas (`scripts/tasas_sector_largo.py`).

- **Numerador**: participantes y jornadas en huelgas ordinarias por gran sector (conflictos desarrollados), 1986–2025: fichero CNAE-93 del banco de series hasta 1999 y monografías desde 2000.
- **Denominador**: afiliados del Régimen General y Minería del Carbón por sector, media anual de datos mensuales. 1986–2008: hoja AFI-2 del fichero CNAE-93 de afiliación del banco de series (`60.xls`), por rama, agregada a sectores con el mismo criterio de la CNAE-93 (secciones C, D y E = industria, incluidas energía y agua). 2009–2025: serie «Regímenes y sector de actividad» (CNAE-2009). En los años de solape (1995–2008) las dos fuentes difieren menos de un 2 % en industria y servicios y un 4–5 % en construcción.
- **Sin el sector agrario**: sus asalariados estuvieron fuera del Régimen General hasta 2012 y su peso en la huelga es mínimo.
- **Tasa** = participantes del periodo ÷ afiliados-año del periodo × 1.000 (periodos de cinco años).
- **Descomposición**: el peso de los servicios entre los huelguistas es tasa × peso en la afiliación, normalizado entre sectores. Se calculan dos contrafactuales: con las tasas de 1986–1990 y el empleo real («si solo cambiara el empleo») y con el empleo de 1986–1990 y las tasas reales («si solo cambiaran las tasas»).
- **Contraste con la Seguridad Social (2012–2025)**: afiliados en huelgas ordinarias por gran sector (HUE-SS-E2) entre los mismos denominadores. Esta fuente sí incluye las huelgas de sector estatales que la estadística de conflictos excluye desde 2017.
- **Límite**: los funcionarios de Clases Pasivas no están en la afiliación pero sus huelgas sí se cuentan, lo que sobrestima la tasa de los servicios, sobre todo antes de 2011. Por eso el cambio de sujeto real sería, si acaso, algo mayor del que se mide.

**Ejemplo del cálculo (gráfico g41 y vista «¿Empleo o cambio de sujeto?» de la web).** Tasas de 1986–1990 por cada 1.000 afiliados: industria 237, construcción 240, servicios 116. Con el empleo de 1986–1990 (328, 107 y 566 de cada 1.000 afiliados) salen 78 + 26 + 66 participaciones: los servicios son el 39 %. Con el empleo de 2021–2025 (135, 61 y 804) y las mismas tasas salen 32 + 15 + 93: los servicios serían el 67 % («Esperado»). El dato real es el 75 %. Se dibujan tres barras apiladas por periodo: reparto del empleo, reparto esperado y reparto real.

Resultado: de los 36 puntos que gana el peso de los servicios entre los huelguistas (del 39 % en 1986–1990 al 75 % en 2021–2025), 28 se explican por el empleo. Las tasas caen casi igual en la industria (−88 %) y en los servicios (−87 %), y la industria sigue haciendo el doble de huelga por afiliado. En la Seguridad Social, en cambio, la distancia entre industria y servicios se reduce de 2,1 a 1,25 veces entre 2012–2015 y 2021–2025.

## 5 ter. Añadidos de la web (diciembre de 2026)

- **Gobiernos (sección 1).** Fondo con el presidente del Gobierno de cada periodo, desde su toma de posesión: Calvo-Sotelo (UCD) hasta diciembre de 1982, González (PSOE) hasta mayo de 1996, Aznar (PP) hasta abril de 2004, Zapatero (PSOE) hasta diciembre de 2011, Rajoy (PP) hasta junio de 2018 y Sánchez (PSOE) desde entonces, en funciones desde su cese del 30 de noviembre de 2026 (Real Decreto 1084/2026, BOE-A-2026-25185), tras las elecciones del 29 de noviembre. Es una referencia temporal, no una explicación. Las normas del BOE siguen disponibles como opción.
- **Huelgas generales que faltan (sección 1).** La estadística de conflictos no recoge el 29-S de 2010 ni el 29-M y el 14-N de 2012, y desde 2017 excluye todas las huelgas generales. Como capa aparte, en color claro y desactivable, se añaden las convocatorias que la Seguridad Social clasifica como huelga general: el 29-M y el 14-N en 2012 y todas desde 2017 (2014–2016 no tienen ninguna). Se suman los afiliados en huelga de cada convocatoria (no la fila «TOTAL» del año, que cuenta a cada persona una sola vez), para que se parezca a cómo cuenta participantes la estadística de conflictos. Sigue siendo otra fuente y otro método, y así se indica en el gráfico. El 29-S de 2010 queda sin dato: la Seguridad Social empieza en 2012. Las jornadas se suman igual. En «Número de huelgas» no se añade nada.
- **Tabla de huelgas generales (sección 1).** Conflictos: total anual de la categoría «huelga general» (1986–2013), que incluye las generales autonómicas y de sector y no separa cada convocatoria. Seguridad Social: cada convocatoria de 2012–2026 (2026 hasta octubre).
- **Línea de referencia (sección 4).** La línea discontinua es el valor del mismo rasgo entre todas las personas afiliadas en 2026, deducido de las tasas oficiales por 1.000 afiliados (HUE-SS-5 y SS-6), que solo se publican desde 2026.
- **Tramos de cinco años (sección 5).** La afiliación por sexo y edad del banco de series solo tiene los tramos 16–19, 20–24, 25–54 y 55 y más (comprobado en el formulario de consulta). Para ver dentro de 25–54 se usan las tasas oficiales de 2026 por tramos de cinco años (HUE-SS-5, ambos sexos, enero–octubre). Participaciones por 100 afiliados = participantes ÷ afiliados implícitos (jornadas ÷ tasa × 1.000).
- **Empleo por sectores (sección 7).** Afiliados del Régimen General y Minería del Carbón por sector, media anual, sin el sector agrario: el mismo denominador que las tasas por sector (5 bis). El cambio de 2008 a 2009 es en parte el paso de la CNAE-93 a la CNAE-2009.
- **Comparación de convocantes (sección 8).** Se pueden marcar varios a la vez y elegir la medida (% de huelgas, de participantes o de jornadas) y una media móvil centrada de tres años (de dos en los extremos).
- **Castellón, Valencia y Alicante en 2026 (sección 11).** Comparación en proporción a los afiliados de cada provincia (afiliados implícitos en la tasa oficial) y acumulado mes a mes tal como se publicó en cada mensual (HUE-SS-4; `scripts/extraer_cv_mensual.py` → `series/35_ss_cv_acumulado_mensual_2026.csv`). Que el salto de 2026 se deba a la huelga de la educación pública valenciana de mayo y junio es una **atribución por fechas**: en mayo la Comunitat Valenciana pierde 95,7 jornadas por 1.000 afiliados (22,6 en España) y la educación 194,5 en toda España, su máximo del año. La estadística no cruza provincia y actividad.

## 6. Comprobaciones

`validar.py` ejecuta **108 comprobaciones contra cifras de control** y **197 controles de coherencia interna**:

- Cifras de control: jornadas anuales de la Seguridad Social 2012–2026; totales de conflictos, ámbitos, resultado y convocantes de 2025; perfil de 2025 y 2026; tasas de 2026 (total, mujeres, temporales, Castellón, Álava, Gipuzkoa) y la posición de Castellón; serie de Castellón en conflictos (2012–2026) y en la Seguridad Social (2022–2026).
- Coherencia: hombres + mujeres = total; suma de edades = total; nacionalidades = total; contratos = total; empresa + sector + general = total de huelgas; privado + público + mixto = total; sectores + generales = total de participantes; perfil = huelgas ordinarias + generales; monografías frente al banco de series.
- Además: las sumas por división cuadran con los totales; el fichero CNAE-93 coincide exactamente con las monografías en 2000–2008; las tasas calculadas reproducen las oficiales de 2026.

Resultado: todo cuadra salvo un redondeo en una cifra de control (ELA convoca el 12,35 % de las huelgas de 2025: 12,3 %, no 12,4 %) y la diferencia ya mencionada del banco de series en 2024.

## 7. Limitaciones

- Las dos estadísticas no cuadran entre sí y no se suman ni comparan.
- Desde 2017 la estadística de conflictos no recoge huelgas generales ni de sector estatales: infravalora las grandes huelgas estatales de la educación y la sanidad.
- La Seguridad Social no incluye a los funcionarios del Régimen de Clases Pasivas (ingresados antes de 2011 en la Administración General del Estado, la Administración de Justicia, las Cortes, los transferidos a las comunidades autónomas, los militares…).
- No hay datos de ocupación; la actividad de la empresa es una aproximación.
- La estadística no publica el cruce de todos los rasgos a la vez: no se puede saber cuántas personas cumplen el perfil tipo completo.
- Cambio de cuestionario en 2014 (resultado, motivos, convocantes); hasta 2013 «con acuerdo» incluye «sin predominio de ninguna de las partes».
- 2026 es provisional y parcial: conflictos hasta agosto (sin convocantes, duración ni resultado) y Seguridad Social hasta octubre.
- Las normas del BOE se marcan como referencia temporal, no como causa. Solo en 2012 la propia estadística vincula huelgas generales con normas concretas.
- Erratas de los ficheros oficiales detectadas y tratadas: en 2009 dos filas sin etiqueta («1 día» y «centros de una empresa»), tomadas por su posición; en el fichero CNAE-93, la fila de diciembre de 2005 de la hoja de ramas está etiquetada como 2006 (se asigna el año contando los meses); la columna TOTAL de HUE-SS-8 tiene enero y febrero intercambiados respecto a HUE-SS-7 (no se usa).
