# Lightbox - Text to Image (React + FastAPI)

Full-stack text-to-image app using free, open-source diffusion models
(FLUX.1-schnell, Stable Diffusion XL, Stable Diffusion 1.5, Tiny-SD).

- **Frontend:** React 18 + Vite
- **Backend:** FastAPI, Pydantic v2, Hugging Face `huggingface_hub`, optional local `diffusers`
- **Features:** two inference backends (HF API / local), model switcher, size presets, steps, guidance, seed, negative prompt, image history with download / reuse settings / delete, pytest suite

## Architecture
```
React UI (5173)  --/api, /outputs proxy-->  FastAPI (8000)  -->  HF Inference API  or  local diffusers
                                                  |
                                           backend/outputs/  (PNG + JSON metadata)
```

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | health check |
| GET | `/api/models` | models, limits, `has_token` |
| POST | `/api/generate` | create an image |
| GET | `/api/images` | history |
| DELETE | `/api/images/{filename}` | delete image |
| GET | `/outputs/{filename}` | serve image file |

Interactive docs: http://127.0.0.1:8000/docs

## Run (development)
Terminal 1 - backend:
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate   |  Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # Windows: copy .env.example .env  -> then add your HF_TOKEN
uvicorn app.main:app --reload --port 8000
```
Terminal 2 - frontend:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## Run (single server)
```bash
cd frontend && npm install && npm run build
cd ../backend && uvicorn app.main:app --port 8000
```
Open http://127.0.0.1:8000 (backend serves the built frontend).

## Local models (optional)
`pip install -r backend/requirements-local.txt`, then pick "This computer" in the UI.

## Tests
```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

## License
MIT
