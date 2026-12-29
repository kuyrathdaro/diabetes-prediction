# Guide for coding agents

Shared instructions for every AI coding agent. `CLAUDE.md` and `GEMINI.md` import this file, so edit only this one.

## Project

A web app that estimates diabetes risk from eight health values. It is educational, not a medical device.

- `backend/`: FastAPI and scikit-learn (logistic regression), Python 3.14
  - `app/main.py`: app, CORS and routers
  - `app/api/v1/`: `POST /predict-diabetes`
  - `app/train.py`: training command, deliberately not an API route
  - `app/core/model.py`: training, loading and prediction
  - `app/core/config.py`: file paths and feature order
  - `app/schemas/diabetes.py`: request schema (snake_case aliases)
- `frontend/`: Nuxt 4, Nuxt UI 4, Pinia and TypeScript, Node 24 LTS
  - `app/utils/fields.ts`: the eight fields, with labels, units, limits and validation
  - `app/components/`: form, result, factor chart and history card
  - `app/stores/diabetes.ts`: prediction and history state
  - `app/services/`: API call and IndexedDB storage

## Run

The dataset and trained model are git-ignored. Download the PIMA dataset (link in `README.md`) to `backend/data/diabetes.csv` first.

Backend, from `backend/` because file paths are relative to it:

```bash
python3.14 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.train            # once, and after scikit-learn upgrades
uvicorn app.main:app --reload  # http://localhost:8000
```

Frontend, from `frontend/`:

```bash
npm install
npm run dev    # http://localhost:3000
npm run typecheck
npm run build  # production build check
```

Set `NUXT_PUBLIC_API_BASE` to point the frontend at another backend, and `ALLOWED_ORIGINS` on the backend to the frontend's address.

## Test

```bash
cd backend && python -m pytest
```

Tests need a trained model. There are no frontend tests: build it and check the page at desktop and phone widths.

Check dependencies for known vulnerabilities:

```bash
cd frontend && npm audit
cd backend && pipx run pip-audit -r requirements.txt
```

## Conventions

- Keep the feature names in `config.py`, the schema and `fields.ts` in step, and the value limits in the last two.
- Never return exception text from the API. Log it instead.
- Skin thickness and insulin are optional. When missing, the model gets 0, as in the training data.
- API responses use `{ "message": ..., "data": ... }` through `api_response`.
- Pin direct Python dependencies in `requirements.txt`, stable releases only, saved as UTF-8.
- `overrides` in `package.json` force patched versions of nested packages. Remove one once `npm audit` stays clean without it.
- Icons come from the installed Lucide set, so the app never calls an icon service.
- In the UI, use Nuxt UI components and Tailwind classes.
- Describe results as an estimate, never a diagnosis, and keep the medical disclaimer.
- Never commit datasets, model files or secrets.
- Commit messages follow the existing style: `feat:`, `fix:`, `docs:`, `chore:`.
- Record notable changes in `CHANGELOG.md`.
- See `PLAN.md` for planned work. Items marked as proposed need the owner's approval first.
