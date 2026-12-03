#!/bin/bash
# Reproduce todo el análisis desde cero: descarga, extracción, validación, gráficos, informe, presentación y datos de la web.
# Uso (desde analisis/): bash ejecutar_todo.sh
set -euo pipefail
cd "$(dirname "$0")"
[ -d .venv ] || { python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt; }
PY=".venv/bin/python -I"
bash scripts/preparar_certificados.sh
bash scripts/descargar.sh
$PY scripts/descargar_extra.py
$PY scripts/inventario.py
$PY scripts/extraer.py
$PY scripts/extraer_perfil.py
$PY scripts/extraer_sexo.py
$PY scripts/extraer_cnae93.py
$PY scripts/extraer_cv_mensual.py
$PY scripts/tasas.py
$PY scripts/tasas_sector_largo.py
$PY scripts/hitos_boe.py
$PY scripts/validar.py
$PY scripts/graficos.py
$PY scripts/informe.py
$PY scripts/presentacion.py
$PY scripts/datos_web.py
echo "Listo: series/, informe/ y ../data/huelgas.json actualizados."
