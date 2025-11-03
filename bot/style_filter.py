import torch, open_clip, numpy as np
from PIL import Image
from pathlib import Path
import requests, io

device = "cuda" if torch.cuda.is_available() else "cpu"
model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="openai")
model = model.to(device).eval()

def image_to_emb(img: Image.Image):
    with torch.no_grad():
        image = preprocess(img).unsqueeze(0).to(device)
        return model.encode_image(image).cpu().numpy()[0]

def load_style_embs(style_dir: Path):
    embs = []
    for p in style_dir.glob("*.*"):
        embs.append(image_to_emb(Image.open(p).convert("RGB")))
    e = np.stack(embs)
    centroid = e.mean(axis=0)
    return centroid / np.linalg.norm(centroid)

STYLE_CENTROID = load_style_embs(Path("data/style_board"))

def score_image(url: str):
    img = Image.open(io.BytesIO(requests.get(url, timeout=20).content)).convert("RGB")
    e = image_to_emb(img)
    e = e / np.linalg.norm(e)
    return float(np.dot(e, STYLE_CENTROID))
