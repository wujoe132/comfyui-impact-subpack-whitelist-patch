"""ComfyUI Impact Subpack whitelist patch.

This dependency-only custom node writes trusted legacy detector model names
into ComfyUI-Impact-Subpack/model-whitelist.txt so Ultralytics .pt face bbox
models can be loaded by Impact Subpack in restricted cloud environments.
"""

from __future__ import annotations

import os
from pathlib import Path

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

MODEL_NAMES = [
    "face_yolov8m.pt",
    "face_yolov8n.pt",
    "face_yolov8s.pt",
]


def _candidate_whitelist_paths() -> list[Path]:
    paths: list[Path] = []

    # Path shown by ComfyDeploy/Impact-Subpack logs.
    paths.append(Path("/comfyui/user/default/ComfyUI-Impact-Subpack/model-whitelist.txt"))

    # Common ComfyUI portable/current working directory fallback.
    cwd = Path.cwd()
    paths.append(cwd / "user" / "default" / "ComfyUI-Impact-Subpack" / "model-whitelist.txt")

    # Environment override, in case a platform uses a different user dir.
    user_dir = os.environ.get("COMFYUI_USER_DIR")
    if user_dir:
        paths.append(Path(user_dir) / "default" / "ComfyUI-Impact-Subpack" / "model-whitelist.txt")
        paths.append(Path(user_dir) / "ComfyUI-Impact-Subpack" / "model-whitelist.txt")

    # De-duplicate while preserving order.
    seen: set[str] = set()
    result: list[Path] = []
    for path in paths:
        key = str(path)
        if key not in seen:
            seen.add(key)
            result.append(path)
    return result


def _patch_whitelist(path: Path) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        existing: set[str] = set()
        if path.exists():
            existing = {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}
        merged = sorted(existing.union(MODEL_NAMES))
        path.write_text("\n".join(merged) + "\n", encoding="utf-8")
        print(f"[impact-subpack-whitelist-patch] wrote {path}: {merged}")
    except Exception as e:
        print(f"[impact-subpack-whitelist-patch] failed to patch {path}: {e}")


for whitelist_path in _candidate_whitelist_paths():
    _patch_whitelist(whitelist_path)
