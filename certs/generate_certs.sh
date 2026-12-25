#!/bin/sh
set -e
CERT_DIR=/certs
if [ -f "$CERT_DIR/server.crt" ] && [ -f "$CERT_DIR/ca.crt" ]; then
  echo "[CERTS] Existing certificates found, skipping."
  exit 0
fi
echo "[CERTS] Generating CA and broker server certificates..."
openssl genrsa -out "$CERT_DIR/ca.key" 2048
openssl req -new -x509 -days 365 -key "$CERT_DIR/ca.key" -out "$CERT_DIR/ca.crt" -subj "/CN=IoT-Guardian-CA"
openssl genrsa -out "$CERT_DIR/server.key" 2048
openssl req -new -key "$CERT_DIR/server.key" -out "$CERT_DIR/server.csr" -subj "/CN=broker"
printf "subjectAltName=DNS:broker,DNS:localhost,IP:127.0.0.1\n" > "$CERT_DIR/extfile.cnf"
openssl x509 -req -in "$CERT_DIR/server.csr" -CA "$CERT_DIR/ca.crt" -CAkey "$CERT_DIR/ca.key" -CAcreateserial -out "$CERT_DIR/server.crt" -days 365 -extfile "$CERT_DIR/extfile.cnf"
chmod 644 "$CERT_DIR/ca.crt" "$CERT_DIR/server.crt" "$CERT_DIR/server.key"
echo "[CERTS] Done!"