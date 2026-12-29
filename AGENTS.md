# Guide for coding agents

Shared instructions for every AI coding agent. `CLAUDE.md` and `GEMINI.md` import this file, so edit only this one.

## Project

A web app that estimates diabetes risk in two ways: `lab` (Pima study, eight health values) and `survey` (CDC BRFSS 2015, nine questions without a blood test). It is educational, not a medical device.

- `backend/`: Python 3.14
  - `app/`: FastAPI web API only. Routes in `app/api/v1/predict.py`: `POST /predict-diabetes` (lab) and `POST /predict-diabetes/survey`. `GET /models` lists what visitors can use. `GET /health` says which versions are loaded. Admin routes in `app/api/v1/admin.py`, with login in `app/core/auth.py` and background training in `app/core/training.py`. `app/core/visibility.py` turns models on or off for visitors, saved in `models/settings.json`. Request schemas in `app/schemas/`
  - `ml/`: scikit-learn models. Must not import from `app/`
    - `lab.py`, `survey.py`: what is specific to each model, as a `ModelSpec`
    - `boosting.py`: gradient boosting, the alternative to each model's logistic regression
    - `registry.py`: the list of models
    - `training/`: trains and evaluates any model
    - `inference/`: `loader.py` keeps the live versions in memory, `predict.py` makes the estimate, `explain.py` says what moved it (weights for logistic regression, exact Shapley values for anything else)
    - `train.py`, `evaluate.py`: only the commands
    - `artifacts.py`: saves versions in `models/<name>/versions/<version>/`; `models/<name>/live.json` names the one that makes predictions
  - `tests/api/`, `tests/ml/`: tests, on made-up data from `tests/conftest.py`
- `frontend/`: Nuxt 4, Nuxt UI 4, Pinia and TypeScript, Node 24 LTS
  - `app/utils/models.ts`: both models, with their fields, labels, limits, wording and validation
  - `app/components/`: model picker, form, result, factor chart and history card
  - `app/stores/diabetes.ts`: prediction and history state
  - `app/pages/admin.vue`, `app/stores/admin.ts`: admin page, rendered in the browser only
  - `app/services/`: API call and IndexedDB storage

## Run

The datasets and trained models are git-ignored. Download both datasets first, as described in `README.md`.

Backend, from `backend/`:

```bash
python3.14 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m ml.train             # once, and after scikit-learn upgrades or changes in ml/
python -m ml.evaluate          # accuracy of each model, saves nothing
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

The tests need no datasets or trained models. They check that the code works, not how good the models are: use `python -m ml.evaluate` for that. There are no frontend tests: build it and check the page at desktop and phone widths.

Check dependencies for known vulnerabilities:

```bash
cd frontend && npm audit
cd backend && pipx run pip-audit -r requirements.txt
```

## Conventions

- Keep field names and value limits in step between the schemas, `models.ts` and the `COLUMNS` in `ml/`.
- To add a model: write its `ModelSpec` in `ml/`, add it to `registry.py`, then add a schema, a route and an entry in `models.ts`.
- Never make training or switching models public. Every `/admin` route except login needs `require_admin`, and `tests/api/test_admin.py` checks it.
- Training from the admin page never goes live by itself, except the first version. `python -m ml.train` does.
- `python -m ml.train` uses logistic regression unless told otherwise, even when the live version uses another algorithm.
- Admin sessions live in memory, so the API runs with one worker.
- Get the live model through `ml.inference.loader`, never from disk on each request.
- Predictions use one core (`ml/inference/predict.py`), because training runs in the same process and would otherwise block them.
- `training/` and `inference/` must not import from each other.
- When a model changes, report its recall and precision before and after, not only its accuracy.
- The survey model's cut-off is the survey average (14%), because a 50% cut-off would miss most cases. Its target includes prediabetes.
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
