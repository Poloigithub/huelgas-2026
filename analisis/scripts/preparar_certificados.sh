#!/bin/bash
# El servidor de mites.gob.es no envía el certificado intermedio de la FNMT («AC Componentes Informáticos»).
# Se descarga, se convierte de DER a PEM y se añade a un bundle junto a los certificados raíz habituales.
# No se desactiva en ningún momento la verificación TLS.
# Uso (desde analisis/): bash scripts/preparar_certificados.sh
set -euo pipefail
mkdir -p certs
curl -sS -o certs/ACCOMP.crt http://www.cert.fnmt.es/certs/ACCOMP.crt
openssl x509 -inform DER -in certs/ACCOMP.crt -out certs/ACCOMP.pem
RAICES=$(python3 -c "import certifi; print(certifi.where())" 2>/dev/null || echo /etc/ssl/cert.pem)
cat "$RAICES" certs/ACCOMP.pem > certs/bundle.pem
openssl x509 -in certs/ACCOMP.pem -noout -subject -enddate
echo "Bundle listo: certs/bundle.pem"
