# 📘 Full-Stack Guide (Hinglish)

## 1. Project ka structure
```
tti-fullstack/
├── backend/                 <- Python (FastAPI)
│   ├── app/
│   │   ├── main.py          <- API routes (/api/generate, /api/images ...)
│   │   ├── generator.py     <- asli AI logic (API + local)
│   │   ├── schemas.py       <- request ka format (Pydantic)
│   │   └── config.py        <- models ki list
│   ├── tests/               <- pytest
│   ├── outputs/             <- bani hui images yahan save hoti hain
│   └── .env.example         <- token ka template
└── frontend/                <- React (Vite)
    └── src/
        ├── App.jsx          <- main state aur logic
        ├── api.js           <- backend ko calls
        └── components/      <- Controls, Stage, Gallery
```

## 2. Flow samjho (interview me bol sakte ho)
1. User React UI me prompt likhta hai aur Generate dabata hai
2. `api.js` -> `POST /api/generate` (JSON) bhejta hai
3. FastAPI `GenerateRequest` se data validate karta hai
4. `generator.generate()` model chalata hai (HF API ya local diffusers)
5. Image `backend/outputs/` me PNG + JSON (settings) ke saath save hoti hai
6. Backend URL return karta hai, React image dikhata hai

## 3. Setup (step by step)
**Requirements:** Python 3.10+, Node.js 18+ (`python --version`, `node --version`)

**Backend (Terminal 1)**
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # Mac/Linux: cp .env.example .env
```
`.env` kholo aur `HF_TOKEN=hf_...` paste karo.
Token kahan se: huggingface.co -> account -> Settings -> Access Tokens -> New token (Read).
```bash
uvicorn app.main:app --reload --port 8000
```
Check: browser me http://127.0.0.1:8000/docs kholo - API docs dikhne chahiye.

**Frontend (Terminal 2)**
```bash
cd frontend
npm install
npm run dev
```
Browser: http://localhost:5173

## 4. Concepts
| Concept | Matlab |
|---|---|
| Diffusion model | Noise se step-by-step image banata hai |
| Steps | Kitni baar saaf kare (zyada = slow, better) |
| Guidance | Prompt ko kitna follow kare (7 ke aas-paas theek) |
| Seed | Same seed + same settings = same image |
| FastAPI | Python ka fast API framework |
| Pydantic | Input validation |
| Vite proxy | Dev me `/api` calls backend (8000) ko forward karta hai |
| CORS | Alag port se calls allow karna |

## 5. Common errors
- **"Cannot reach the backend"** -> backend chalu nahi hai (Terminal 1 check karo)
- **"HF_TOKEN missing"** -> `backend/.env` banao, token daalo, backend restart karo
- **Rate limit / 429 / 503** -> free limit ya model busy; thodi der baad try karo ya dusra model chuno
- **`npm` not found** -> Node.js install karo (nodejs.org)
- **Local mode error** -> `pip install -r requirements-local.txt`

## 6. GitHub par push
```bash
git init
git add .
git commit -m "Initial commit: full-stack text-to-image app"
git branch -M main
git remote add origin https://github.com/<USERNAME>/text-to-image-fullstack.git
git push -u origin main
```
GitHub par pehle empty repo banao (README mat add karna). `.env` aur `node_modules` `.gitignore` me hain, push nahi honge. Token kabhi share mat karo.
Tip: app ka ek screenshot `docs/demo.png` me daalo aur README me `![demo](docs/demo.png)` lagao.

## 7. Resume
**Project:** Lightbox - Text-to-Image Generator | React, FastAPI, Hugging Face, Diffusers, Python

- Built a full-stack text-to-image web app with a React (Vite) frontend and a FastAPI backend serving open-source diffusion models (FLUX.1-schnell, Stable Diffusion XL/1.5).
- Designed REST APIs (generate, history, delete, model catalog) with Pydantic validation, safe file handling and structured error responses.
- Implemented dual inference backends: Hugging Face Inference API for GPU-free use and local `diffusers` pipelines for offline generation.
- Built a responsive UI with model/size/steps/seed controls, loading states, image history, download and settings reuse; wrote pytest API tests.

Skills: `Python, FastAPI, React, JavaScript, Hugging Face Diffusers, REST APIs, Git/GitHub, pytest`

## 8. Aage kya add karein
Image-to-image, prompt enhancer (LLM), user login, Docker, Hugging Face Spaces / Render par deploy.
