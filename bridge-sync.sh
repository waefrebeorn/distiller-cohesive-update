#!/bin/bash
# bridge-sync.sh — cohesive-update step 4: keep both Distiller
# devices on the SAME app registry.
#
# Pushes apps.json to both devices and (on the v1) applies the
# registry-driven menu patch if not yet applied. Run from this
# machine (the one with the cohesive-update folder).
set -e

V1_IP="${V1_IP:-192.168.1.251}"
V2_IP="${V2_IP:-192.168.1.70}"
PASS="${PASS:-one}"
DIR="$(cd "$(dirname "$0")" && pwd)"
REGISTRY="$DIR/apps.json"

log() { echo "[$(date -Iseconds)] $*"; }

log "=== distiller cohesive sync ==="

log "1/3 push registry -> v1 ($V1_IP)"
sshpass -p "$PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=8 \
  "distiller@$V1_IP" "mkdir -p ~/cohesive-update" 2>/dev/null || true
sshpass -p "$PASS" scp -o StrictHostKeyChecking=no \
  "$REGISTRY" "distiller@$V1_IP:~/cohesive-update/apps.json"
log "   v1 apps.json updated"

log "2/3 push registry -> v2 ($V2_IP)"
sshpass -p "$PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=8 \
  "distiller@$V2_IP" "mkdir -p ~/cohesive-update" 2>/dev/null || true
sshpass -p "$PASS" scp -o StrictHostKeyChecking=no \
  "$REGISTRY" "distiller@$V2_IP:~/cohesive-update/apps.json"
log "   v2 apps.json updated"

log "3/3 v1: ensure registry-driven menu patch is present"
sshpass -p "$PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=8 \
  "distiller@$V1_IP" '
  if ! grep -q "cohesive-update: registry-driven menu" \
      ~/DistillerSDK/examples/main.py 2>/dev/null; then
    echo "  applying registry patch (original preserved as main.py.orig)"
    cp ~/DistillerSDK/examples/main.py ~/DistillerSDK/examples/main.py.orig
    cat >> ~/DistillerSDK/examples/main.py <<'"'"'EOF'"'"'
'"$(cat "$DIR/main-registry-patch.py")"'
EOF
    echo "  patch applied"
  else
    echo "  patch already applied"
  fi
'

log "=== sync complete ==="
log "v1 menu: registry-driven (8 beta apps + any new entries)"
log "v2 UI:   reads the same apps.json"
