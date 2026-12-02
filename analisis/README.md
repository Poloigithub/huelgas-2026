# Análisis reproducible

Todo el análisis se regenera desde los ficheros oficiales con un solo comando:

```bash
cd analisis
bash ejecutar_todo.sh
```

Requisitos: Python 3.9 o superior, `curl` y `openssl`. El script crea un entorno virtual (`.venv`) con las dependencias de `requirements.txt` (xlrd, openpyxl, matplotlib y pandas). La descarga ocupa unos 50 MB en `datos/` (excluida del repositorio).

## Pasos

| Orden | Script | Qué hace | Salida |
|---|---|---|---|
| 1 | `scripts/preparar_certificados.sh` | Añade el certificado intermedio de la FNMT a un *bundle* (el servidor del MITES no lo envía) | `certs/bundle.pem` |
| 2 | `scripts/descargar.sh` | Monografías 2000–2025, mensuales de 2026 y notas metodológicas | `datos/anual/`, `datos/mensual/`, `datos/notas/` |
| 3 | `scripts/descargar_extra.py` | Publicaciones de diciembre de afiliados 2019–2025, banco de series de huelgas (1982–2025 y CNAE-93) y de afiliación | `datos/ss_dic/`, `datos/series_largas/`, `datos/afiliacion/` |
| 4 | `scripts/inventario.py` | Lista todas las hojas de cada fichero | `series/inventario_hojas.csv` |
| 5 | `scripts/extraer.py` | Series principales (conflictos y Seguridad Social) | `series/01` a `14` |
| 6 | `scripts/extraer_perfil.py` | Actividad por división, perfil de 2018 deducido y grupos de actividad | `series/15` a `18` |
| 7 | `scripts/extraer_sexo.py` | Cruces por sexo (edad, nacionalidad, contrato, sector) 2018–2026 | `series/20` |
| 8 | `scripts/extraer_cnae93.py` | Sectores y ramas 1986–2008 | `series/26` |
| 9 | `scripts/tasas.py` | Tasas por grupo con afiliación como denominador y calibración con las oficiales | `series/23` a `25` |
| 9a | `scripts/tasas_sector_largo.py` | Tasas de huelga por gran sector 1986–2025 y descomposición empleo / tasas | `series/31` a `34` |
| 9b | `scripts/hitos_boe.py` | Normas marcadas como hitos; con `--verificar` comprueba cada identificador en boe.es | `series/27` |
| 10 | `scripts/validar.py` | 108 cifras de control y 197 controles de coherencia | informe en pantalla |
| 11 | `scripts/graficos.py` | 40 gráficos PNG (incluye `graficos_perfil.py`, `graficos_sexo.py` y `graficos_periodos.py`) | `informe/graficos/`, `series/19`, `21`, `22`, `28` a `30` |
| 12 | `scripts/informe.py` | Informe en Markdown | `informe/informe-huelgas.md` |
| 13 | `scripts/presentacion.py` | Presentación de 25 diapositivas 16:9 | `informe/informe-huelgas.pdf` |
| 14 | `scripts/datos_web.py` | Datos de la web | `../data/huelgas.json` |

Módulos auxiliares: `leer.py` (lectura de .xls y .xlsx), `tabla.py` (búsqueda de filas por etiqueta y columnas por cabecera), `leer_html.py` (tablas del banco de series), `indicadores.py` (indicadores comunes), `sondeo.py` y `ver.py` (exploración de hojas desde la terminal).

## Series (`series/`)

| Fichero | Contenido |
|---|---|
| `01_serie_larga_1982_2025.csv` | Huelgas, participantes y jornadas (total y generales), banco de series |
| `02_conflictos_anual_2000_2026.csv` | Conflictos: totales, generales, ámbito, sector institucional, motivación, convenio, duración y resultado |
| `03_convocantes_2000_2025.csv` | % de huelgas, participantes y jornadas por convocante |
| `04_sectores_conflictos_2000_2026.csv` | Grandes sectores, educación y sanidad (conflictos) |
| `05_territorio_conflictos_2000_2026.csv` | Comunidades y provincias seleccionadas (conflictos) |
| `06` a `08` | Seguridad Social: huelgas ordinarias por contrato, huelgas generales por convocatoria y por sector |
| `09_ss_perfil_2019_2026.csv` | Perfil por sexo, edad, nacionalidad y contrato |
| `10` | Educación y sanidad en la Seguridad Social |
| `11_ss_territorio_2019_2026.csv` | Comunidades y provincias (Seguridad Social) |
| `12` a `14` | Tasas oficiales por 1.000 afiliados de 2026 |
| `15`, `16`, `18` | Participantes por división y por grupo de actividad (Seguridad Social y conflictos) |
| `17`, `19` | Perfil de 2018 deducido y evolución del perfil 2018–2026 |
| `20`, `21` | Cruces por sexo y jóvenes por sexo |
| `22` | Perfil tipo de 2026 |
| `23` a `25` | Afiliación (medias anuales), tasas por grupo 2012–2026 y calibración |
| `26`, `28`, `29` | Sectores y actividades desde 1986 (anual y por periodos) |
| `27_hitos_boe.csv` | Normas marcadas como hitos, con enlace al BOE |
| `30_tasas_actividad_2019_2026.csv` | Jornadas por 1.000 afiliados por grupo de actividad |
| `31` a `34` | Afiliación por sector 1986–2025, tasas por sector y periodo, descomposición y contraste con la Seguridad Social |

La metodología completa está en [`../METODOLOGIA.md`](../METODOLOGIA.md).
