#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python - <<'PY'
from fetch_models import FILES, fetch
name = 'loras/BuFlat.safetensors'
fetch(name, FILES[name])
print('SHA-256 OK', name)
PY
mkdir -p "${COMFYUI_DIR:-/root/ComfyUI}/user/default/workflows/"
cp -n workflows/Anima-SnapRef-BuFlat.json "${COMFYUI_DIR:-/root/ComfyUI}/user/default/workflows/"
bash install_snapref.sh
