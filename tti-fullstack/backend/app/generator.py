"""Core logic: prompt -> image. FastAPI se alag rakha hai taaki test/reuse easy ho."""
from __future__ import annotations

import json
import os
import random
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from PIL import Image

from .config import BACKENDS, MAX_SIZE, MIN_SIZE, OUTPUT_DIR

SAFE_NAME = re.compile(r"^[A-Za-z0-9_\-]+\.png$")


# ----------------------------- helpers -----------------------------
def slugify(text: str, max_len: int = 40) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return (slug[:max_len].strip("-")) or "image"


def build_filename(prompt: str, seed: int, now: Optional[datetime] = None) -> str:
    now = now or datetime.now()
    return f"{now:%Y%m%d_%H%M%S}_{slugify(prompt)}_{seed}.png"


def normalize_size(value: int) -> int:
    value = max(MIN_SIZE, min(MAX_SIZE, int(value)))
    return (value // 8) * 8


def resolve_seed(seed) -> int:
    if seed is None or str(seed).strip() in ("", "-1"):
        return random.randint(0, 2**31 - 1)
    return int(float(seed))


def has_token() -> bool:
    token = os.getenv("HF_TOKEN", "").strip()
    return bool(token) and not token.startswith("hf_xxxx")


def image_item(path: Path) -> dict:
    meta_path = path.with_suffix(".json")
    meta = {}
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            meta = {}
    return {
        "filename": path.name,
        "url": f"/outputs/{path.name}",
        "created_at": datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds"),
        "meta": meta,
    }


def list_images(limit: int = 60) -> list[dict]:
    if not OUTPUT_DIR.exists():
        return []
    files = sorted(OUTPUT_DIR.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [image_item(p) for p in files[:limit]]


def delete_image(filename: str) -> bool:
    if not SAFE_NAME.match(filename):
        raise ValueError("Invalid file name.")
    path = OUTPUT_DIR / filename
    if not path.exists():
        return False
    path.unlink()
    meta = path.with_suffix(".json")
    if meta.exists():
        meta.unlink()
    return True


def get_models_info() -> dict:
    out = {}
    for backend, models in BACKENDS.items():
        out[backend] = [{"label": label, **cfg} for label, cfg in models.items()]
    return out


# --------------------------- API backend ---------------------------
def _generate_api(prompt, negative, cfg, width, height, steps, guidance, seed) -> Image.Image:
    if not has_token():
        raise ValueError(
            "HF_TOKEN missing. Create a free token at huggingface.co/settings/tokens "
            "and put it in backend/.env as HF_TOKEN=..."
        )
    from huggingface_hub import InferenceClient

    client = InferenceClient(model=cfg["id"], token=os.getenv("HF_TOKEN", "").strip())
    kwargs = {"width": width, "height": height, "num_inference_steps": steps}
    if cfg["supports_negative"] and negative:
        kwargs["negative_prompt"] = negative
    if cfg["supports_guidance"]:
        kwargs["guidance_scale"] = guidance
    try:
        return client.text_to_image(prompt, seed=seed, **kwargs)
    except TypeError:  # purane huggingface_hub me 'seed' nahi hota
        return client.text_to_image(prompt, **kwargs)


# --------------------------- Local backend ---------------------------
_PIPELINES: dict = {}


def _generate_local(prompt, negative, cfg, width, height, steps, guidance, seed) -> Image.Image:
    try:
        import torch
        from diffusers import AutoPipelineForText2Image
    except ImportError as exc:
        raise ValueError("Local mode needs: pip install -r requirements-local.txt") from exc

    model_id = cfg["id"]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if model_id not in _PIPELINES:
        dtype = torch.float16 if device == "cuda" else torch.float32
        pipe = AutoPipelineForText2Image.from_pretrained(model_id, torch_dtype=dtype)
        _PIPELINES[model_id] = pipe.to(device)
    generator = torch.Generator(device="cpu").manual_seed(seed)
    result = _PIPELINES[model_id](
        prompt=prompt,
        negative_prompt=negative or None,
        width=width,
        height=height,
        num_inference_steps=steps,
        guidance_scale=guidance,
        generator=generator,
    )
    return result.images[0]


# ----------------------------- public -----------------------------
def generate(
    prompt: str,
    negative: str = "",
    backend: str = "api",
    model_label: Optional[str] = None,
    width: int = 512,
    height: int = 512,
    steps: Optional[int] = None,
    guidance: float = 7.0,
    seed=None,
) -> dict:
    prompt = (prompt or "").strip()
    if not prompt:
        raise ValueError("Prompt is empty. Describe the image you want to see.")
    if backend not in BACKENDS:
        raise ValueError(f"Unknown backend: {backend}")

    models = BACKENDS[backend]
    model_label = model_label if model_label in models else next(iter(models))
    cfg = models[model_label]

    width, height = normalize_size(width), normalize_size(height)
    steps = int(steps) if steps else cfg["default_steps"]
    steps = max(1, min(cfg["max_steps"], steps))
    seed = resolve_seed(seed)
    negative = (negative or "").strip()

    fn = _generate_api if backend == "api" else _generate_local
    image = fn(prompt, negative, cfg, width, height, steps, float(guidance), seed)

    meta = {
        "prompt": prompt,
        "negative_prompt": negative,
        "backend": backend,
        "model_label": model_label,
        "model": cfg["id"],
        "width": width,
        "height": height,
        "steps": steps,
        "guidance": guidance,
        "seed": seed,
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / build_filename(prompt, seed)
    image.save(path)
    path.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return image_item(path)
