from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List

from PIL import Image


def _normalize_label(name: str) -> str:
    cleaned = re.sub(r"[_\-]+", " ", name)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or "образ"


def detect_items(image_src: str, min_score: float = 0.2) -> List[Dict]:
    """Простейший распознаватель элементов одежды."""
    path = Path(image_src)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_src}")

    with Image.open(path) as img:
        img.verify()

    label = _normalize_label(path.stem)
    item = {
        "label": label,
        "label_ru": label,
        "color_ru": "универсальный",
        "score": max(min_score, 0.95),
        "box": [0.0, 0.0, 1.0, 1.0],
        "image_path": str(path),
    }
    return [item]
