# Changelog

All notable changes to this project will be documented in this file.

---

## [Unreleased]

### Added
- "Try an example" fills in one of four samples at random, with lower and higher risks
- The forms ask for consent before health answers go to the server. It is asked on every visit, and can be withdrawn by unticking the box. The test for the next 10 years sends nothing, so it doesn't ask
- A line below each form that names the terms and says where the answers go
- `NUXT_PUBLIC_CONTACT` (`CONTACT` in `.env`) shows who to ask about privacy on the privacy page
- Every result says not to rely on it, and links to a new page on when to see a doctor, with symptoms, tests and emergency signs from the CDC
- Below the options, the app says what the chosen one tells you, whom it suits and whom it suits less
- A third way to estimate: the risk of getting type 2 diabetes in the next 10 years, with the published FINDRISC points. It runs in the browser, so the answers never reach the server
- Diagrams in the README of the parts, the path from the form to the result, and training
- Accuracy by age and sex, on the admin page and in `python -m ml.evaluate`. Versions trained before this don't have it
- BMI calculator in both forms, from height and weight in metric or US units
- "What if" sliders below a result, for BMI and glucose. The server doesn't count these, and they aren't saved to the history
- Browser tests (`npm run e2e`), and a GitHub workflow that runs all tests, the build and the vulnerability checks on every pull request
- Postgres, for model versions, admin settings, admin sign-ins, activity and estimates per day. It stores no health values. `DATABASE_URL` is now required. Existing model versions are imported at the first start
- `docker compose up --build` starts everything, and trains the models the first time. It needs a `.env` file, see `.env.example`
- Demo mode (`DEMO=1`), to try the app on made-up data
- The admin page shows recent activity and estimates per day, and a restart no longer signs the admin out
- `GET /health`, and a Docker health check that uses it
- Each estimate says which model version made it (`model_version`)
- Admin page at `/admin` to train models, compare versions and switch between them. Set `ADMIN_PASSWORD` to turn it on
- Gradient boosting as a second algorithm, from the admin page or with `--algorithm boosting`. Logistic regression stays the default
- The admin can turn either way of estimating on or off for visitors
- AGENTS.md, CLAUDE.md, GEMINI.md and PLAN.md
- A second way to estimate risk: nine questions without a blood test, using the CDC Diabetes Health Indicators survey. Train it with `python -m ml.train`
- `python -m ml.evaluate` measures recall, precision and accuracy with cross-validation. Training records the same numbers in `metadata.json`
- Risk percentage and contributing factors in the API and the interface
- Dark mode, an example button, and deleting single history entries

### Changed
- The terms say when not to use the app, that estimates come without warranty, and that its makers aren't liable as far as the law allows
- The page on when to see a doctor follows the CDC's rules for using its content: source, no endorsement, and links to the free originals
- The privacy page says exactly what leaves the browser, what the server keeps and what the browser keeps
- The model without a blood test learns from NHANES instead of a CDC phone survey, and asks one more question: whether a parent, brother or sister has diabetes. Tested on the same people, it finds 83.4% of cases instead of 75.7%, precision goes from 32.1% to 32.4% and accuracy from 69.3% to 68.2%. Its target is now diabetes, without prediabetes, but with people who don't know they have it. Get the data with `python -m ml.nhanes`, then train the survey model again. Until then, the live version keeps its own questions
- `GET /models` also names the dataset behind each model
- The admin page no longer compares the scores of versions trained on different datasets
- The survey model also counts twice the average for a person's age as higher, and says "High for your age". Under 35 it finds 53.8% of cases instead of 19.9%, and flags 13.6% of people without diabetes instead of 1.5%. Overall recall goes from 77.2% to 78.1%, precision from 30.8% to 29.7% and accuracy from 72.7% to 71.2%. Train the survey model again to use it
- Survey results show the average for the person's age
- The lab model counts a risk of 35% or more as higher, instead of 50%. It finds 72.8% of people with diabetes instead of 57.5%. Of the people it flags, 63.6% have diabetes instead of 72.5%, and accuracy goes from 77.5% to 75.8%. Train the lab model again to use it
- The lab API's message says "Higher estimated risk" or "Lower estimated risk", no longer that the person is or is not diabetic
- Models are loaded once and kept in memory instead of read from disk for every prediction
- Model code is split into `ml/training/` and `ml/inference/`. The commands stay the same
- Model code moved from `app/` to `ml/`. Train with `python -m ml.train` instead of `python -m app.train`, and retrain once because each training is now saved as a version in `models/<name>/versions/`
- Tests no longer need the datasets or trained models
- Redesigned interface
- Frontend moved to Nuxt 4 and Node 24, which clears 60 known vulnerabilities in the old packages
- Skin thickness and insulin are optional
- Backend moved to Python 3.14 with current stable, pinned dependencies. Retrain any existing model: files saved by an older scikit-learn may not load correctly

### Security
- Removed the public `/train-model` endpoint. Train with `python -m ml.train` instead
- The API only accepts browser requests from `ALLOWED_ORIGINS` (default `http://localhost:3000`)
- The API rejects out-of-range values and no longer returns internal error text
- Patched `glob`, a nested package that Nuxt uses to build the app, with an override

### Fixed
- On a low window beside the form, the new percentage stayed hidden above the screen. The page now scrolls to it
- Screen readers read the answers to choice questions without the question
- The API answered "server error" instead of "invalid value" to numbers such as `NaN`. Its validation errors no longer repeat what was sent
- With gradient boosting live, estimates took seconds while a model was training
- Decimal values such as a BMI of 33.6 could not be submitted
- A prediction made after reloading the page erased earlier history
- The history page cut off the prediction and overflowed on phones
- `npm ci` failed on Linux, and Docker used the wrong API setting

---

## [1.1.0] - 2025-06-20

### Added
- Demo GIF added to README.md
- "Reset" button added to the prediction form

### Changed
- Update README.md

---

## [1.0.1] - 2025-06-17

### Change
- Update README.md

---

## [1.0.0] - 2025-05-27

### Added
- Initial release of Diabetes Prediction app
- FastAPI backend for diabetes prediction using PIMA Diabetes Dataset
- Nuxt 3 frontend with:
  - Prediction input form
  - Result display with badge styles
  - IndexedDB-powered local prediction history
  - History table with Nuxt UI
  - Clear history functionality
- Docker support for both frontend and backend
- Documentation and setup instructions