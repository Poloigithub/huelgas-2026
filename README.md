# ¿Quién hace huelga en España? 1982–2026

Web y análisis reproducible de la **Estadística de Huelgas y Cierres Patronales** del Ministerio de Trabajo y Economía Social (MITES): cuánta huelga se hace, quién la hace (sexo, edad, nacionalidad, contrato, actividad), quién la convoca, por qué motivos, dónde, y una sección fija para la **provincia de Castellón**.

Elaborado por **@poloi** usando Claude Opus 5.5 · diciembre de 2026.

## Qué hay en este repositorio

| Ruta | Contenido |
|---|---|
| `index.html`, `assets/` | La web: una sola página con 12 secciones interactivas, metodología y fuentes. Sin dependencias externas. |
| `data/huelgas.json` | Todos los datos que muestra la web, generados desde las series (no hay cifras escritas a mano en el JavaScript). |
| `analisis/scripts/` | Código Python: descarga, extracción, validación, tasas, gráficos, informe, presentación y datos de la web. |
| `analisis/series/` | Las series extraídas en CSV (34 ficheros) e inventario de hojas por año. |
| `analisis/informe/` | Informe completo en Markdown (41 gráficos PNG) y presentación en PDF (25 diapositivas). |
| [`METODOLOGIA.md`](METODOLOGIA.md) | Fuentes, definiciones, decisiones y comprobaciones, paso a paso. |
| [`BITACORA.md`](BITACORA.md) | Registro del trabajo: qué se hizo, en qué orden, qué errores aparecieron y cómo se resolvieron. |
| [`analisis/README.md`](analisis/README.md) | Cómo reproducir todo desde cero. |

## Ver la web en local

La web carga `data/huelgas.json` con `fetch`, así que hay que servirla (no basta con abrir el fichero):

```bash
python3 -m http.server 8000
```

y abrir `http://localhost:8000`.

## Reproducir el análisis

```bash
cd analisis && bash ejecutar_todo.sh
```

Descarga los ficheros oficiales (unos 50 MB), extrae las series, las valida, regenera gráficos, informe, presentación y `data/huelgas.json`. Detalles en [`analisis/README.md`](analisis/README.md).

## Principales resultados

- **Menos huelgas, más jornadas.** De más de 1.000 huelgas al año hasta 1993 a entre 487 y 898 desde 2014; pero 2026 (enero–octubre) ya es el año con más jornadas perdidas en huelgas ordinarias desde que la Seguridad Social tiene datos (1.375.596, un 81 % más que en 2012).
- **Del taller al servicio público.** La industria pasa del 52 % de los huelguistas (1991–1995) al 24 % (2021–2026); el sector público, del 15 % (2000–2004) al 61 % (2023–2026).
- **¿Empleo o cambio de sujeto?** De los 36 puntos que ganan los servicios entre los huelguistas desde 1986–1990, 28 se deben al crecimiento de su empleo; por afiliado, la industria sigue haciendo el doble de huelga. Pero con la Seguridad Social, en 2021–2025 los servicios ya paran casi tanto como la industria.
- **Perfil tipo (2026):** mujer, de 30 a 49 años, española, con indefinido a jornada completa y de la educación o la sanidad. Lo que más distingue a quien hace huelga es la actividad: la educación reúne el 45 % de los huelguistas y el 6,9 % de los afiliados.
- **Jóvenes:** los menores de 25 hacen entre 2 y 7 veces menos huelga que los de 25 a 54; entre ellos, las chicas paran más a menudo que los chicos en 8 de 9 años, pero los chicos pierden más días por huelga.
- **Castellón:** tercera provincia por intensidad huelguística en 2026 (188,9 jornadas por 1.000 afiliados), tras Álava y Gipuzkoa.

## Fuentes

Ministerio de Trabajo y Economía Social: Estadística de Huelgas y Cierres Patronales (monografías anuales 2000–2025, publicaciones mensuales de 2026 y de diciembre de 2019–2025) y banco de series (huelgas desde 1982 y afiliación a la Seguridad Social). Boletín Oficial del Estado para las fechas de las normas. Datos descargados el 1 de diciembre de 2026; los de 2026 son provisionales.
