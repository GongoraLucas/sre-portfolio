#!/usr/bin/env bash
# verify.sh de m00-slo
# 1) Pruebas automáticas del reto (TestVisible*: léelas cuando quieras; TestOculto*: por honor,
#    no las leas antes de tu primer intento completo).
# 2) Debajo, añade tú los chequeos del resto de entregables del módulo (ver README.md).
set -uo pipefail
cd "$(dirname "$0")"

fallas=0
ok()    { echo "OK     $1"; }
falla() { echo "FALLA  $1"; fallas=$((fallas + 1)); }

if HARNESS_SOLUCION="$PWD/slo_budget.py" python3 -m unittest test_validacion 2>&1 | tail -n 25; then
  ok "pruebas automáticas del reto"
else
  falla "pruebas automáticas del reto (python3 -m unittest -v test_validacion para el detalle)"
fi

# Tus chequeos adicionales, por ejemplo:
# [ -f NOTES.md ] && ok "NOTES.md" || falla "falta NOTES.md"

echo
if [ "$fallas" -eq 0 ]; then echo "TODO EN VERDE"; exit 0; else echo "$fallas chequeo(s) fallaron"; exit 1; fi
