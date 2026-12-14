"""FastAPI backend.  Run (backend/ folder se):  uvicorn app.main:app --reload --port 8000"""
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from fastapi import FastAPI, HTTPException, Query  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from . import generator  # noqa: E402
from .config import FRONTEND_DIST, MAX_SIZE, MIN_SIZE, OUTPUT_DIR  # noqa: E402
from .schemas import GenerateRequest  # noqa: E402

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Text to Image API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/models")
def models():
    return {
        "backends": generator.get_models_info(),
        "limits": {"min_size": MIN_SIZE, "max_size": MAX_SIZE},
        "has_token": generator.has_token(),
    }


@app.post("/api/generate")
def generate(req: GenerateRequest):
    # normal `def` => FastAPI isko threadpool me chalata hai, server block nahi hota
    try:
        return generator.generate(
            prompt=req.prompt,
            negative=req.negative_prompt,
            backend=req.backend,
            model_label=req.model,
            width=req.width,
            height=req.height,
            steps=req.steps,
            guidance=req.guidance,
            seed=req.seed,
        )
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    except Exception as err:  # network, quota, model loading...
        raise HTTPException(status_code=502, detail=f"Image generation failed: {err}")


@app.get("/api/images")
def images(limit: int = Query(60, ge=1, le=200)):
    return {"images": generator.list_images(limit)}


@app.delete("/api/images/{filename}")
def remove_image(filename: str):
    try:
        deleted = generator.delete_image(filename)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    if not deleted:
        raise HTTPException(status_code=404, detail="Image not found.")
    return {"deleted": filename}


app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

# Production: `npm run build` ke baad poora frontend bhi isi server se milega
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
