# Inventario de fuentes – Estadística de Huelgas y Cierres Patronales (MITES)

Generado el 1-12-2026 a partir de los ficheros de `datos/`. Detalle por hoja en `inventario_hojas.csv` (1.408 hojas).

## Ficheros descargados

| Carpeta | Contenido | Años |
|---|---|---|
| `datos/anual/` | 26 monografías anuales (.xlsx 2000–2011, .xls 2012–2025) | 2000–2025 |
| `datos/mensual/` | 8 mensuales de conflictos (`hue_MM_26`) + 10 de afiliados (`hue_SS_MM_26`) | ene–ago 2026 / ene–oct 2026 |
| `datos/ss_dic/` | Afiliados en huelga, publicación de diciembre (`hue_SS_12_YY`) | 2019, 2020, 2021 |
| `datos/series_largas/` | Banco de series (expinterweb): huelgas, participantes y jornadas por tipo, acumulado a diciembre; fichero CNAE-93 por sector y rama (mensual) | 1982–2025 / 1986–2008 |
| `datos/anuario/` | Capítulo HUE del Anuario 2025 y tabla HUE-01 del Anuario 2001 | — |
| `datos/notas/` | 5 notas metodológicas (incluida `Nota_informativa_AFI_HUE.pdf`, enlazada en la web) | — |

## Cuatro épocas de formato

| Época | Hojas | Notas |
|---|---|---|
| 2000–2013 | `I.1`…`I.13`, `II.1`…`II.4` (+ hojas `Cont`) | CNAE-93 hasta 2011; CNAE-2009 desde 2012. Provincias en `II.1`/`cont1`. |
| 2014–2021 | `HUE-E1`, `HUE-I.1`…`I.6`, `HUE-II.1`…`II.4`, `HUE-III.1`…`III.5` | Formato actual, solo conflictos. |
| 2022–2025 | Lo anterior + `HUE-SS-E1`, `SS-E2`, `SS-I`, `SS-II`, `SS-III` | Primeras tablas de afiliados en monografías. 2025 añade `HUE-I.7`. |
| 2026 (mensual) | Conflictos: `HUE-R1…R3`, `E1`, `E2`, `1…8` · Afiliados: `HUE-SS-R1…R4`, `E1…E4`, `SS-1…SS-8` | CNAE 2025. `SS-5…SS-8` (tasas por 1.000 afiliados) solo desde la publicación de junio de 2026. |

## Cobertura por variable

| Variable | Fuente | Hoja(s) | Desde | Hasta | Observaciones |
|---|---|---|---|---|---|
| Huelgas, participantes, jornadas (total España) | Conflictos | banco de series | **1982** | 2025 | Huelgas generales separadas desde 1986; empresa/sector desde 2014 |
| Ídem, con detalle | Conflictos | `I.1` / `HUE-I.1` / `HUE-R1` | 2000 | ago 2026 | |
| Participantes y jornadas por gran sector | Conflictos | CNAE-93 del banco de series | 1986 | 2008 | Mensual |
| Ámbito empresa/sector, público/privado | Conflictos | `I.1`–`I.2` / `HUE-I.1` / `HUE-R1` | 2000 | ago 2026 | |
| Tipo de convenio y motivación | Conflictos | `I.3`, `I.6` / `HUE-I.2` / `HUE-R1` | 2000 | ago 2026 | Categorías de motivación agrupadas desde 2014 |
| Convocantes (% huelgas y % participantes) | Conflictos | `I.7` / `HUE-I.3` | 2000 | 2025 | **CGT y CIG solo desde 2014** (antes van en «otros»; aparece INTG). CNT solo hasta 2013. **No hay datos de 2026** |
| Tamaño y duración | Conflictos | `I.8`–`I.11` / `HUE-I.4`, `II.2`–`II.4` | 2000 | 2025 | No en mensuales 2026 |
| Resultado (% con acuerdo) | Conflictos | `I.13` / `HUE-I.6` | 2000 | 2025 | No en mensuales 2026 |
| Sector y rama/división | Conflictos | `I.4.2` / `HUE-II.1` / `HUE-4` | 2000 | ago 2026 | CNAE-93 2000–2011, CNAE-2009 2012–2025, CNAE 2025 en 2026 |
| Comunidad autónoma y provincia | Conflictos | `II.1`+`cont1` / `HUE-III.1` / `HUE-3` | 2000 | ago 2026 | **Castellón disponible desde 2000** |
| Participantes y jornadas, huelgas ordinarias, por contrato | Afiliados SS | `HUE-SS-E1` | 2012 | oct 2026 | |
| Huelgas generales, por contrato | Afiliados SS | `HUE-SS-E2` / `SS-E3` | 2012 | oct 2026 | Con fechas de cada convocatoria |
| Por gran sector (ordinarias) | Afiliados SS | `HUE-SS-E2` (dic.) | 2012 | oct 2026 | |
| Sexo, edad, nacionalidad | Afiliados SS | `HUE-SS-R1` (dic.) / `HUE-SS-I` | **2019** | oct 2026 | 2019–2021 solo en publicaciones de diciembre; en monografías desde 2022. 2018 se puede deducir de las variaciones interanuales de 2019 |
| Sexo × contrato (6 tipos: indef./temp. × completa/parcial) | Afiliados SS | `HUE-SS-I` / `SS-R2` | 2022 | oct 2026 | 2019–2021: por comprobar en `SS-R2` |
| Por CCAA | Afiliados SS | `HUE-SS-R3`, `SS-4` | 2019 | oct 2026 | |
| Por provincia | Afiliados SS | `HUE-SS-III` / `SS-5` | **2022** | oct 2026 | |
| Jornadas por 1.000 afiliados (y peso entre afiliados) | Afiliados SS | `HUE-SS-5…8` | **2026** | oct 2026 | Sin serie anterior. Columna TOTAL de `SS-8` con enero y febrero intercambiados respecto a `SS-7` |
| Antes de 1982 | — | — | — | — | No hay nada descargable. El Anuario solo enlaza ediciones desde 2001 |

## Huelgas generales dentro de «conflictos»: no es homogéneo

| Período | Tratamiento |
|---|---|
| 2000–2013 | Sí incluye huelgas generales como categoría aparte (por ejemplo, 2002: 4,26 millones de participantes, el 20-J) |
| 2010 | Excluye el 29-S y las huelgas del 8 de junio en la Administración |
| 2012 | Excluye el 29-M, el 14-N y la del 22-M en educación (las regionales sí entran) |
| 2013 | Excluye la del 9-M en educación |
| 2014–2016 | Fila «Huelgas generales» vacía |
| desde 2017 | Según la nota oficial, excluye las huelgas generales y las huelgas de sector de ámbito nacional |

## Comprobaciones contra los datos que se dieron
- Jornadas de la Seguridad Social, 2012–2026: cuadran todas con `hue_SS_10_26` (la versión de la monografía de 2025 da 536.144 para 2024 y la de 2022 da 471.264 para 2021).
- Conflictos de 2025 (648 / 329.636 / 709.771), ámbitos y convocantes de 2025: cuadran.
- Castellón, conflictos 2012–2026 y Seguridad Social 2022–2026 (8.780 / 41.999 / 188,9): cuadran.
