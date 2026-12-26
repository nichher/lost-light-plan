#!/bin/bash
# pack.sh OUT FILE.cms : the only way results leave the laptop. Sealed files and the result key, encrypted to cert.pem. Hidden plan, hidden key and viewing key are NOT packed.
set -eu; HERE=$(cd "$(dirname "$0")" && pwd); O=$1; K=${HP_KEYS:-$HOME/.lostlight}; F=$(realpath -m "$2")
tar cz -C "$O" --exclude=gaia --exclude=gaia2 --exclude=src --exclude='*.csv' . -C "$K" result.key | openssl cms -encrypt -binary -stream -aes-256-cbc -outform DER -out "$F" "$HERE/cert.pem"; echo "packed $(stat -c %s "$F") bytes"
