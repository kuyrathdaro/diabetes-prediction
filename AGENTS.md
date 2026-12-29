# Guide for coding agents

Shared instructions for every AI coding agent. `CLAUDE.md` and `GEMINI.md` import this file, so edit only this one.

## Project

A web app that estimates diabetes risk from eight health values. It is educational, not a medical device.

- `backend/`: FastAPI and scikit-learn (logistic regression), Python 3.14
  - `app/main.py`: app, CORS and routers
  - `app/api/v1/`: `POST /predict-diabetes` and `POST /train-model`
  - `app/core/model.py`: training, loading and prediction
  - `app/core/config.py`: file paths and feature order
  - `app/schemas/diabetes.py`: request schema (snake_case aliases)
- `frontend/`: Nuxt 3, Nuxt UI 3, Pinia and TypeScript
  - `components/Form.vue`: input form and Zod validation
  - `stores/diabetes.ts`: prediction state and IndexedDB history
  - `services/diabetes.ts`: API call

## Run

The dataset and trained model are git-ignored. Download the PIMA dataset (link in `README.md`) to `backend/data/diabetes.csv` first.

Backend, from `backend/` because file paths are relative to it:

```bash
python3.14 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload                   # http://localhost:8000
curl -X POST http://localhost:8000/train-model  # once, and after scikit-learn upgrades
```

Frontend, from `frontend/`:

```bash
npm install
npm run dev    # http://localhost:3000
npm run build  # production build check
```

Set `NUXT_PUBLIC_API_BASE` to point the frontend at another backend.

## Test

```bash
cd backend && python -m pytest
```

Tests need a trained model. There are no frontend tests: build it and check the page at desktop and phone widths.

Known issue: both backend tests currently fail because they look for `prediction` at the top level of the response, but the API returns it under `data`.

## Conventions

- Keep the feature names and order in `config.py`, the schema, the form and the history table in step.
- API responses use `{ "message": ..., "data": ... }` through `api_response`.
- Pin direct Python dependencies in `requirements.txt`, stable releases only, saved as UTF-8.
- In the UI, use Nuxt UI components and Tailwind classes.
- Describe results as an estimate, never a diagnosis, and keep the medical disclaimer.
- Never commit datasets, model files or secrets.
- Commit messages follow the existing style: `feat:`, `fix:`, `docs:`, `chore:`.
- Record notable changes in `CHANGELOG.md`.
- See `PLAN.md` for planned work. Items marked as proposed need the owner's approval first.
