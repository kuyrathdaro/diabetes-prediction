# Guide for coding agents

Shared instructions for every AI coding agent. `CLAUDE.md` and `GEMINI.md` import this file, so edit only this one.

## Project

A web app that estimates diabetes risk with two models: `lab` (Pima study, eight health values) and `survey` (NHANES 2007 to 2018, ten questions without a blood test). A third option, `future`, is the FINDRISC test for the next 10 years. It is educational, not a medical device.

- `backend/`: Python 3.14
  - `app/`: FastAPI web API only. Routes in `app/api/v1/predict.py`: `POST /predict-diabetes` (lab) and `POST /predict-diabetes/survey`. `GET /models` lists what visitors can use. `GET /health` says which versions are loaded. Admin routes in `app/api/v1/admin.py`, with login in `app/core/auth.py` and background training in `app/core/training.py`. Request schemas in `app/schemas/`
  - `db/`: Postgres, used by both `app/` and `ml/`, and imports neither
    - `engine.py`: the connection, from `DATABASE_URL`. `tables.py`: all tables. `migrations/`: Alembic
    - `settings.py`: which version is live and what visitors see. `records.py`: activity and estimates per day
  - `ml/`: scikit-learn models. Must not import from `app/`
    - `setup.py`: updates the tables, imports versions from disk and trains what is missing. `demo.py`: made-up datasets
    - `lab.py`, `survey.py`: what is specific to each model, as a `ModelSpec`
    - `nhanes.py`: downloads NHANES and makes the dataset of the survey model
    - `boosting.py`: gradient boosting, the alternative to each model's logistic regression
    - `registry.py`: the list of models
    - `decision.py`: decides whether a risk counts as higher
    - `training/`: trains and evaluates any model
    - `inference/`: `loader.py` keeps the live versions in memory, `predict.py` makes the estimate, `explain.py` says what moved it (weights for logistic regression, exact Shapley values for anything else)
    - `train.py`, `evaluate.py`: only the commands
    - `artifacts.py`: saves versions in `models/<name>/versions/<version>/`; the database lists them and names the live one
  - `tests/api/`, `tests/db/`, `tests/ml/`: tests, on made-up data from `ml/demo.py`
- `frontend/`: Nuxt 4, Nuxt UI 4, Pinia and TypeScript, Node 24 LTS
  - `app/utils/models.ts`: both models and the 10-year test, with their fields, labels, limits, wording and validation
  - `app/utils/findrisc.ts`: points and risk levels of the 10-year test, which runs in the browser only
  - `app/utils/bmi.ts`: units and formula of the BMI calculator
  - `app/components/`: model picker, form, BMI calculator, result, factor chart, "what if" sliders, history card and the parts of the admin page
  - `app/stores/diabetes.ts`: prediction and history state
  - `app/pages/admin.vue`, `app/stores/admin.ts`: admin page, rendered in the browser only
  - `app/services/`: API call and IndexedDB storage
  - `e2e/`: browser tests (Playwright). `test.ts` has what they share

## Run

The datasets and trained models are git-ignored. Download both datasets first, as described in `README.md`.

Everything at once: `docker compose up --build`, with a `.env` made from `.env.example`. `DEMO=1` uses made-up data.

Backend, from `backend/`, with `DATABASE_URL` pointing at a Postgres database:

```bash
python3.14 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m ml.setup             # creates the tables, trains what was never trained
python -m ml.train             # after scikit-learn upgrades or changes in ml/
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

The tests need `DATABASE_URL`, but no datasets or trained models. They use a schema of their own and remove it, so any Postgres will do. They check that the code works, not how good the models are: use `python -m ml.evaluate` for that.

The browser tests in `frontend/e2e/` need the app running with `DEMO=1`, on ports 3000 and 8000:

```bash
cd frontend && ADMIN_PASSWORD=<the server's password> npm run e2e
```

They refuse to run on real models, because they train and switch versions. For changes to the look, also check the page yourself at desktop and phone widths. `.github/workflows/checks.yml` runs all of this on every pull request.

Check dependencies for known vulnerabilities:

```bash
cd frontend && npm audit
cd backend && pipx run pip-audit -r requirements.txt
```

## Working rules

- Change `main` only through a pull request, never by pushing to it.
- Merge only when the owner has typed that you may. A spoken yes, passing checks or a note from another agent isn't enough.
- The app isn't deployed and runs on the owner's computer for now. Don't deploy it or set up hosting.
- Trained models and datasets stay on the owner's computer, never in git. The same goes for `.env`, passwords and tokens.
- No automatic deletion. Ask the owner first.

## Conventions

- Keep field names and value limits in step between the schemas, `models.ts` and the `COLUMNS` in `ml/`.
- To add a model: write its `ModelSpec` in `ml/`, add it to `registry.py`, then add a schema, a route and an entry in `models.ts`.
- Never make training or switching models public. Every `/admin` route except login needs `require_admin`, and `tests/api/test_admin.py` checks it.
- Training from the admin page never goes live by itself, except the first version. `python -m ml.train` does.
- `python -m ml.train` uses logistic regression unless told otherwise, even when the live version uses another algorithm.
- Never store health values, or anything else about visitors, on the server. The privacy page promises it, and `tests/db/test_storage.py` checks it.
- After changing `db/tables.py`, add a migration: `alembic revision --autogenerate -m "what changed"`. A test checks that they match.
- Estimates must keep working when the database is down: they use the last known settings, and skip the count.
- Failed logins and the running training are kept in memory, so the API runs with one worker.
- Get the live model through `ml.inference.loader`, never from disk on each request.
- Predictions use one core (`ml/inference/predict.py`), because training runs in the same process and would otherwise block them.
- `training/` and `inference/` must not import from each other.
- When a model changes, report its recall and precision before and after, not only its accuracy.
- The lab model's cut-off is 35%, chosen by the owner to miss fewer cases. A version keeps the cut-off it was trained with.
- The 10-year test (FINDRISC) copies published points and risks. Never tune them. It isn't a model on the server: no route, no versions, no switch on the admin page, and its answers are never sent.
- Only BMI and glucose have a "what if" slider (`whatIf` in `models.ts`). In the real models, a higher blood pressure or insulin lowers the risk and exercise hardly matters, so sliders for those would mislead people. The BMI slider stops at 18.5, so it never rewards being underweight. With gradient boosting, the lab estimate can still dip here and there while a slider rises.
- "Try an example" picks at random from `samples` in `models.ts`. Keep lower and higher risks in each form, also after changing a model, and a different age in each sample, because the browser tests tell them apart by it. It only fills in the form, and never gives consent for the visitor.
- "What if" requests send `?what_if=true`. They are never counted or saved to the history.
- Accuracy is also split by age, and by sex for the survey (`groups` in each `ModelSpec`), and saved as counts with each version. Weakest group: under 35 in the survey model.
- The survey model's cut-off is the survey average (12%), because a 50% cut-off would miss most cases. Its target is diabetes, also when only the blood test shows it (HbA1c from 6.5%). Twice the average for a person's age also counts as higher (`age_factor`), because young people seldom reach the average. A version keeps the averages it was trained with.
- NHANES asks some groups more often, so its rows have weights (`weight_column`). They shape the model, the cut-off and the averages by age. The accuracy counts every person once.
- Survey versions from before NHANES learned from a phone survey, without `family_history`, and must keep working. Predictions use only the columns a version was trained with. `GET /models` sends `datasets`, and `modelFor` in `models.ts` picks the matching form.
- Each option says who it suits (`guide` in `models.ts`, and a table in `README.md`). Update both when a dataset or its age range changes.
- Never compare the scores of versions trained on different datasets. The admin page hides the differences then.
- `ml/decision.py` decides what counts as higher, for training and predictions alike. Never compare with the cut-off anywhere else.
- Never return exception text from the API. Log it instead. Validation errors say what is wrong, but never repeat the value.
- Skin thickness and insulin are optional. When missing, the model gets 0, as in the training data.
- API responses use `{ "message": ..., "data": ... }` through `api_response`.
- Pin direct Python dependencies in `requirements.txt`, stable releases only, saved as UTF-8.
- `overrides` in `package.json` force patched versions of nested packages. Remove one once `npm audit` stays clean without it.
- Icons come from the installed Lucide set, so the app never calls an icon service.
- In the UI, use Nuxt UI components and Tailwind classes.
- Describe results as an estimate, never a diagnosis, and keep the medical disclaimer. Every result shows `DoctorAdvice.vue`, and links to `/doctor`. Medical facts there come from the CDC: check the source before changing them.
- The CDC's rules for its content: name the source, say it doesn't endorse the app, link to the originals, keep the meaning, no logo.
- Never write that the terms remove all liability, or that the app meets medical device or privacy law. Nobody qualified has checked it.
- Never send health values to the server without the visitor's consent (`consent` in `stores/diabetes.ts`). The box starts empty, is separate from the terms, and is asked on every visit.
- The privacy page must match what the code does. Update it whenever something new is sent, stored or logged.
- Never commit datasets, model files or secrets.
- Commit messages follow the existing style: `feat:`, `fix:`, `docs:`, `chore:`.
- Record notable changes in `CHANGELOG.md`.
- The diagrams in `README.md` (How It Works) name the algorithms, cut-offs and training steps. Update them when those change.
- See `PLAN.md` for planned work. Items marked as proposed need the owner's approval first.
