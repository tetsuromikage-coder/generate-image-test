#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
app="${COMFYUI_DIR:-/root/ComfyUI}"
test -f "$app/main.py" || { echo "Set COMFYUI_DIR to your ComfyUI directory"; exit 1; }
rev=17f91ee098db14f203b81faa06d39c219fc8d312
target="$app/custom_nodes/snapref"
if [[ ! -e "$target" ]]; then
    tmp=$(mktemp -d)
    trap 'rm -rf -- "$tmp"' EXIT
    git -C "$tmp" init -q
    git -C "$tmp" fetch --depth 1 https://github.com/ArcAnima/SnapRef.git "$rev"
    git -C "$tmp" checkout -q FETCH_HEAD -- comfyui_nodes/snapref LICENSE
    cp -R "$tmp/comfyui_nodes/snapref" "$target"
    cp "$tmp/LICENSE" "$target/LICENSE"
else
    echo "Keeping existing SnapRef node at $target"
fi
mkdir -p "$app/input" "$app/user/default/workflows"
cp -n extra_model_paths.yaml "$app/"
cp -n workflows/Anima-SnapRef-v3.json "$app/user/default/workflows/"
if [[ -f SnapRef-demo.png ]]; then cp -n SnapRef-demo.png "$app/input/"; fi
python - <<'PY'
from fetch_models import FILES, fetch
for name, digest in FILES.items():
    if name.startswith(("text_encoders/", "vae/","diffusion_models/anima-base-", "loras/snapref_")):
        fetch(name, digest)
        print("SHA-256 OK", name)
PY
echo "Check extra_model_paths.yaml for /workspace/models and restart ComfyUI."
