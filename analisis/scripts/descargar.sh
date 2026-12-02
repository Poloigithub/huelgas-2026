#!/bin/bash
# Descarga los ficheros de la Estadística de Huelgas y Cierres Patronales (MITES).
# Uso: bash scripts/descargar.sh   (desde ./huelgas)
set -u
CA=certs/bundle.pem
B=https://www.mites.gob.es/estadisticas/hue
D=datos
mkdir -p $D/anual $D/mensual $D/notas
get() { # url destino
  [ -s "$2" ] && return 0
  code=$(curl -sS --cacert $CA -o "$2" -w "%{http_code}" "$1")
  [ "$code" = "200" ] || { echo "FALLO $code $1"; rm -f "$2"; }
}
for y in $(seq 2000 2025); do
  yy=$(printf %02d $((y-2000)))
  ext=xls; [ $y -le 2011 ] && ext=xlsx
  get "$B/hue$yy/hue_monografica_$y.$ext" "$D/anual/hue_monografica_$y.$ext"
done
i=0
for m in ene feb mar abr may jun jul ago sep oct; do
  i=$((i+1)); mm=$(printf %02d $i)
  if [ $i -le 8 ]; then
    get "$B/hue26${m}publicacion/hue_${mm}_26.xls" "$D/mensual/hue_${mm}_26.xls"
  fi
  get "$B/hue26${m}publicacion/hue_SS_${mm}_26.xls" "$D/mensual/hue_SS_${mm}_26.xls"
done
for n in "Notas_metodologicas_(Conflictos_Desarrollados).pdf" "Notas_metodologicas_(Afiliados_en_Huelgas).pdf" "Diferencias_metodologicas.pdf" "Nota_informativa_CNAE_2025_HUE.pdf"; do
  get "$B/$n" "$D/notas/$n"
done
echo hecho
