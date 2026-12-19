#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
app="${COMFYUI_DIR:-/root/ComfyUI}"
test -f "$app/main.py"
export PIP_CACHE_DIR="$HOME/.cache/pip"
python -m pip install onnxruntime opencv-python-headless scikit-image matplotlib
python - <<'PY'
from fetch_models import FILES,fetch
for name,sha in FILES.items():
    if name.startswith(('annotators/','model_patches/anima-lllite-pose-', 'model_patches/anima-lllite-depth-', 'model_patches/anima-lllite-any-test-like-v2.')):
        fetch(name,sha)
PY
dest="$app/custom_nodes/comfyui_controlnet_aux"
if [[ ! -e "$dest" ]]; then
    tmp=$(mktemp -d)
    rev=31f5a0558a8453ba1305d5fc10b4f75ed8f82b7c
    git -C "$tmp" init -q
    git -C "$tmp" fetch --depth 1 https://github.com/Fannovel16/comfyui_controlnet_aux.git "$rev"
    git -C "$tmp" checkout -q FETCH_HEAD -- __init__.py log.py utils.py hint_image_enchance.py lvminthin.py LICENSE.txt src node_wrappers/dwpose.py node_wrappers/depth_anything_v2.py
    cat > "$tmp/config.yaml" <<'YAML'
annotator_ckpts_path: /workspace/models/annotators
custom_temp_path: /tmp
USE_SYMLINKS: false
EP_list: ["CPUExecutionProvider"]
YAML
    mkdir -p "$dest"
    cp -R "$tmp"/*.py "$tmp"/{config.yaml,LICENSE.txt,src,node_wrappers} "$dest/"
fi
bash install_snapref_buflat.sh
cp -n workflows/Anima-SnapRef-{Composition,Layout}.json "$app/user/default/workflows/"
if [[ -f Composition-demo.png ]]; then cp -n Composition-demo.png "$app/input/"; fi
echo 'Restart ComfyUI and reload the browser.'
