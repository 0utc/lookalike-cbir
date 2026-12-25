# Lookalike

Visual-first product search (CBIR e-commerce): upload or photograph an item, optionally add a few words,
and get visually similar products from a catalog, ranked by similarity.
Course mini-project "Python pour les sciences de données" (2026/2027).
Team: Aissati Oussama, Afallah Bilal. Scope: [SCOPE.md](SCOPE.md) · Tasks: [TASKS.md](TASKS.md) · Progress: [PROGRESS.md](PROGRESS.md).

| Part | Tech |
|------|------|
| Front-end | React + Vite + Tailwind (`frontend/`) |
| API | FastAPI + SQLite (`api/`) |
| Retrieval core | ONNX Runtime + FAISS, MobileNetV2 and DINOv2-Small (`core/`) |
| Data | Amazon Berkeley Objects subset: 6,888 products, 12 categories |

## 1. Requirements
- **Python 3.11** (3.12 also works) and **Node.js 18 or newer** (includes `npm`).
- About 1 GB of free disk space for the data. No GPU and no PyTorch needed to run the app.

## 2. Install
Run these commands from the project root.

**Windows (PowerShell)**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
**Linux / macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Get the data (once, about 250 MB)
```
python scripts/fetch_data.py
```
It downloads the full catalog (`data/catalog_full.db`, `data/images_full/`) and the precomputed vectors
(`data/embeddings/`) from the GitHub Releases `data-full-v1` and `embeddings-v1`, and unpacks them.
Add `--only tiny` for the 500-product catalog. Nothing in `data/` is committed to Git.

Then create your configuration file:
```
cp .env.example .env          # Windows: copy .env.example .env
```
The defaults match the layout above; edit `.env` only if you moved the data.

## 4. Run
Open **two terminals** in the project root (activate the virtual environment in the first one).

**Terminal 1 - API** (port 8000)
```
uvicorn api.main:create_app --factory --reload
```
Check: http://localhost:8000/api/v1/health shows `{"status":"ok","catalog_size":6888}`.
Interactive API docs: http://localhost:8000/docs.

**Terminal 2 - front-end** (port 5173)
```
cd frontend
npm install        # first time only
npm run dev
```
Open **http://localhost:5173**.

> **Search engine in use.** The API uses the real engine (`core/retrieval_engine.py`) when it is wired in
> (task B3b); until then it uses the random stub engine from `core/stub_engine.py`, and image search
> returns unrelated products. Text search and the catalog pages are real in both cases.

### Try it from a phone
Connect the phone to the same Wi-Fi, start the front-end with `npm run dev -- --host`, and open
`http://<your-computer-ip>:5173` on the phone. "Prendre une photo" opens the camera.

## 5. Use
1. **Home:** type a description, choose or drag an image (or take a photo), then **Rechercher**.
   The button is enabled only for a valid image (JPEG, PNG or WebP, 5 MB max) or a non-empty text.
2. **Results:** sorted from most to least similar, with a similarity bar. Use the filters (category,
   price, brand, in stock) and the model selector (MobileNetV2 or DINOv2-Small), then **Appliquer**.
3. **Product page:** details and **Trouver des produits similaires**.
4. **Admin** (`/admin`): add, edit or delete products with the `ADMIN_TOKEN` from `.env`
   (needs the admin routes of the API, task B3c).

Prices and stock are **simulated**. Product data and images come from Amazon Berkeley Objects
(Amazon.com), licence CC BY 4.0 ([docs/DATA.md](docs/DATA.md)).

## 6. Tests
```
python -m pytest -q            # back-end, retrieval core, data checks
cd frontend && npm test        # front-end (pages, validation, errors)
```
Tests that need data you have not downloaded are skipped automatically.

## 7. Project layout
```
api/         FastAPI routes, validation, error format         core/        retrieval engine (no web code)
frontend/    React app                                        scripts/     data build, extraction, checks
docs/        contracts (OpenAPI, DB, embeddings), wireframes  notebooks/   Colab/Kaggle feature extraction
eval/        evaluation scripts                               tests/       pytest suite
```
Design documents: [docs/CONTRACT_DB.md](docs/CONTRACT_DB.md), [docs/openapi.yaml](docs/openapi.yaml),
[docs/CONTRACT_EMBEDDINGS.md](docs/CONTRACT_EMBEDDINGS.md), [docs/PREPROCESSING.md](docs/PREPROCESSING.md),
[docs/SERVING_CHECK.md](docs/SERVING_CHECK.md). External resources: [REFERENCES.md](REFERENCES.md).

## 8. Troubleshooting
| Problem | Fix |
|---------|-----|
| `uvicorn: command not found` | Activate the virtual environment (step 2). |
| API stops with "unable to open database file" | Run `python scripts/fetch_data.py` and check the paths in `.env`. |
| The page loads but shows "Connexion impossible" | The API is not running: start Terminal 1. |
| Port 8000 or 5173 already used | Stop the other program, or `uvicorn ... --port 8001` and set `VITE_API_TARGET=http://localhost:8001` before `npm run dev`. |
| `npm install` fails | Check `node --version` (18 or newer). |
