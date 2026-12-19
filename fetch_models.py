"""Download missing Anima files and verify their SHA-256 digests."""
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile

import requests

ROOT = Path("/workspace/models")
BASE = "https://huggingface.co/circlestone-labs/Anima/resolve/main/split_files/"
FILES = {
    "model_patches/anima-lllite-any-test-like-v2.safetensors": "8863424f04a2445815a827b22cbda557a085d2752e05fab54a2b303821a9e3b2",
    "model_patches/anima-lllite-pose-1.safetensors": "ddb543be5e74ce8ca79ae45807aa0c1328a4888e00706727c6fd7100dde7c864",
    "model_patches/anima-lllite-depth-1.safetensors": "81357e51cd59874b4fbdda1eb3117aa73eafe36cc7efb9cf80a152d6bc8d0602",
    "annotators/yzd-v/DWPose/dw-ll_ucoco_384.onnx": "724f4ff2439ed61afb86fb8a1951ec39c6220682803b4a8bd4f598cd913b1843",
    "annotators/yzd-v/DWPose/yolox_l.onnx": "7860ae79de6c89a3c1eb72ae9a2756c0ccfbe04b7791bb5880afabd97855a411",
    "annotators/depth-anything/Depth-Anything-V2-Small/depth_anything_v2_vits.pth": "715fade13be8f229f8a70cc02066f656f2423a59effd0579197bbf57860e1378",
    "diffusion_models/anima-base-v1.0.safetensors": "bd43b7cffe1ed1153d9c41e7beb2f18cb1273eafbaa3af3edd6a173dc90a006e",
    "loras/snapref_v3.safetensors": "bb386052eb97e8339c26711c05d297fbd5e7e555dedf29ab2f01542b62bbc655",
    "model_patches/anima-lllite-inpainting-v2.safetensors": "5242e677d2be34ee70ca7c97c3b14ff5ee49838c03fc1e60ac4852a180db6ef5",
    "diffusion_models/anima-aesthetic-v1.1.safetensors": "3c1868387a3a1ff504bbb87c33678321965ead381fcf87afbd0264daa600c082",
    "text_encoders/qwen_3_06b_base.safetensors": "cd2a512003e2f9f3cd3c32a9c3573f820bb28c940f73c57b1ddaa983d9223eba",
    "vae/qwen_image_vae.safetensors": "a70580f0213e67967ee9c95f05bb400e8fb08307e017a924bf3441223e023d1f",
    "loras/BuFlat.safetensors": "ac3f565a7251c62890b1a164f77aa5688fe84ea62ecca4b1eed4dd3dce544421",
}


def fetch(name, expected):
    target = ROOT / name
    if target.exists():
        with target.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != expected:
                raise SystemExit(f"Existing file has unexpected SHA-256: {target}")
        return
    url = BASE + name
    if name.startswith("model_patches/"):
        url = "https://huggingface.co/Comfy-Org/Anima-LLLite/resolve/main/" + name
    if name.startswith("annotators/"):
        _, owner, repo, file = name.split("/")
        url = f"https://huggingface.co/{owner}/{repo}/resolve/main/{file}"
    headers = {}
    if name == "loras/snapref_v3.safetensors":
        url = "https://huggingface.co/0ppxnhximxr/snapref-v3/resolve/main/snapref_v3.safetensors"
    elif name == "loras/BuFlat.safetensors":
        url = "https://civitai.com/api/download/models/3484713?fileId=3392304"
        token = Path.home() / ".civitai-token"
        if not token.is_file():
            raise SystemExit("BuFlat requires ~/.civitai-token or a manual download.")
        headers["Authorization"] = "Bearer " + token.read_text().strip()
    target.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with NamedTemporaryFile(dir=target.parent, suffix=".part", delete=False) as tmp:
        part = Path(tmp.name)
    try:
        with requests.get(url, headers=headers, stream=True, timeout=120) as response:
            if response.status_code != 200:
                raise SystemExit(f"{name}: HTTP {response.status_code}")
            with part.open("wb") as out:
                for chunk in response.iter_content(1024 * 1024):
                    digest.update(chunk)
                    out.write(chunk)
        if digest.hexdigest() != expected:
            raise SystemExit(f"Download failed SHA-256 verification: {name}")
        part.rename(target)
    finally:
        part.unlink(missing_ok=True)


if __name__ == "__main__":
    for name, expected in FILES.items():
        fetch(name, expected)
        print("SHA-256 OK", name, flush=True)
