from __future__ import annotations

from difflib import SequenceMatcher
from typing import Dict, Iterable, List

try:
    from .style_filter import score_image
except Exception:  # pragma: no cover - falls back when CLIP недоступен
    def score_image(_: str) -> float:  # type: ignore
        return 0.0


def build_query(item: Dict) -> str:
    parts: List[str] = []
    color = item.get("color_ru")
    label = item.get("label_ru") or item.get("label")
    if color:
        parts.append(str(color))
    if label:
        parts.append(str(label))
    return " ".join(parts) or "одежда"


def _text_similarity(query: str, title: str) -> float:
    if not query or not title:
        return 0.0
    return SequenceMatcher(None, query.lower(), title.lower()).ratio()


def _score_product(query: str, product: Dict) -> Dict:
    text_score = _text_similarity(query, product.get("title", ""))
    clip_score = 0.0
    image_url = product.get("image_url")
    if image_url:
        try:
            clip_score = score_image(image_url)
        except Exception:
            clip_score = 0.0
    combined = clip_score * 0.7 + text_score * 0.3
    scored = dict(product)
    scored["clip_score"] = clip_score
    scored["text_score"] = text_score
    scored["combined_score"] = combined
    return scored


def rank_products_by_similarity(item: Dict, products: Iterable[Dict], topk: int = 1) -> List[Dict]:
    query = build_query(item)
    scored = [_score_product(query, prod) for prod in products]
    scored.sort(key=lambda x: x.get("combined_score", 0.0), reverse=True)
    return scored[:topk]
