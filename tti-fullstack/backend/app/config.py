"""Saari settings yahin. Naya model add karna ho to dictionary me add karo."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", BASE_DIR / "outputs")).resolve()
FRONTEND_DIST = BASE_DIR.parent / "frontend" / "dist"

API_MODELS = {
   "FLUX.1-schnell (fast, great quality)": {
       "id": "black-forest-labs/FLUX.1-schnell",
        "supports_negative": False,
        "supports_guidance": False,
       "default_steps": 4,
       "max_steps": 12,
   },
   "Stable Diffusion XL": {
       "id": "stabilityai/stable-diffusion-xl-base-1.0",
       "supports_negative": True,
       "supports_guidance": True,
       "default_steps": 25,
       "max_steps": 50,
   },
}

LOCAL_MODELS = {
   "Tiny SD (CPU friendly, ~1 GB)": {
       "id": "segmind/tiny-sd",
       "supports_negative": True,
       "supports_guidance": True,
       "default_steps": 20,
       "max_steps": 50,
   },
   "Stable Diffusion 1.5 (GPU recommended)": {
       "id": "stable-diffusion-v1-5/stable-diffusion-v1-5",
       "supports_negative": True,
       "supports_guidance": True,
       "default_steps": 25,
       "max_steps": 50,
   },
}

BACKENDS = {"api": API_MODELS, "local": LOCAL_MODELS}

MIN_SIZE = 256
MAX_SIZE = 1024
