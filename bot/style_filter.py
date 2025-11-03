from __future__ import annotations

import io
from pathlib import Path
from typing import Optional

from PIL import Image, UnidentifiedImageError

from .http_utils import get_bytes

try:  # noqa: SIM105 - explicit flag is clearer
    import numpy as np
    import open_clip
    import torch
except Exception:  # pragma: no cover - fallback when deps отсутствуют
    np = None  # type: ignore
    open_clip = None  # type: ignore
    torch = None  # type: ignore


_DEVICE: Optional[str] = None
_MODEL = None
_PREPROCESS = None
_STYLE_CENTROID = None


def _ensure_model():
    global _MODEL, _PREPROCESS, _DEVICE
    if _MODEL is not None:
        return
    if open_clip is None or torch is None:
        raise RuntimeError("open_clip/torch are not installed")
    _DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    model, _, preprocess = open_clip.create_model_and_transforms(
        "ViT-B-32", pretrained="openai")
    _MODEL = model.to(_DEVICE).eval()
    _PREPROCESS = preprocess


def _image_to_emb(img: Image.Image):
    if torch is None:
        raise RuntimeError("torch is not available")
    _ensure_model()
    assert _MODEL is not None and _PREPROCESS is not None and _DEVICE is not None
    with torch.no_grad():
        image = _PREPROCESS(img).unsqueeze(0).to(_DEVICE)
        return _MODEL.encode_image(image).cpu().numpy()[0]


def _load_style_embs(style_dir: Path):
    if np is None:
        raise RuntimeError("numpy is not available")
    if not style_dir.exists():
        raise FileNotFoundError(
            f"Style board directory not found: {style_dir}")
    embs = []
    for path in style_dir.iterdir():
        if not path.is_file():
            continue
        try:
            img = Image.open(path).convert("RGB")
        except UnidentifiedImageError:
            continue
        embs.append(_image_to_emb(img))
    if not embs:
        raise ValueError(
            f"Style board directory {style_dir} does not contain valid images")
    e = np.stack(embs)
    centroid = e.mean(axis=0)
    return centroid / np.linalg.norm(centroid)


def _ensure_style_centroid():
    global _STYLE_CENTROID
    if _STYLE_CENTROID is not None:
        return
    _STYLE_CENTROID = _load_style_embs(Path("data/style_board"))


def _open_image_from_source(src: str) -> Image.Image:
    if src.startswith(("http://", "https://")):
        raw = get_bytes(src, timeout=25)
        try:
            img = Image.open(io.BytesIO(raw))
        except UnidentifiedImageError as exc:
            raise ValueError(
                f"Remote is not an image or unsupported format: {exc}") from exc
        return img.convert("RGB")
    path = Path(src)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {src}")
    return Image.open(path).convert("RGB")


def score_image(src: str) -> float:
    if open_clip is None or torch is None or np is None:
        return 0.0
    _ensure_style_centroid()
    img = _open_image_from_source(src)
    emb = _image_to_emb(img)
    emb = emb / np.linalg.norm(emb)
    assert _STYLE_CENTROID is not None
    return float(np.dot(emb, _STYLE_CENTROID))
