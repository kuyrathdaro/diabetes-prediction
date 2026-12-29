# Diabetes Prediction

A full-stack web application for estimating diabetes risk, using the PIMA Diabetes Dataset or answers from a CDC health survey.  
This project features a FastAPI backend for machine learning inference and a Nuxt 4 frontend with IndexedDB-powered history, modern UI, and responsive design.

![Screenshot](assets/screenshot.png)

---

## Features

- **Frontend (Nuxt 4 + Nuxt UI + Pinia)**
  - Two ways to estimate: with lab results, or with nine questions and no blood test
  - Shows the estimated risk as a percentage, and what raised or lowered it
  - History of predictions stored locally in IndexedDB (even after reload)
  - Works on phones and desktops, in light and dark mode
  - Delete single history entries or clear them all
  - Password-protected admin page to train, compare and switch model versions

- **Backend (FastAPI)**
  - REST API for diabetes prediction
  - Two models: PIMA lab results, and the CDC Diabetes Health Indicators survey (2015)
  - Handles input validation and error reporting

---

## Tech Stack

- **Frontend:** Nuxt 4, Nuxt UI, Pinia, IndexedDB (via idb), TypeScript
- **Backend:** FastAPI, Python, scikit-learn (or similar ML library)
- **Other:** Docker support, modern best practices

---

## Getting Started

### Prerequisites

- Node.js 24 LTS (22.22.3 or newer also works)
- Python 3.14
- Docker (optional, for containerized deployment)

---

## Dataset Setup

The app has two models, each with its own dataset. Save the files in `backend/data/`:

| Model | Dataset | Save as |
|---|---|---|
| With lab results | [PIMA Diabetes Dataset](https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database) | `backend/data/diabetes.csv` |
| Without a blood test | [CDC Diabetes Health Indicators](https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators) ([direct download](https://archive.ics.uci.edu/static/public/891/data.csv)) | `backend/data/cdc_diabetes.csv` |

---

## Backend Setup

1. **Install dependencies:**
    ```bash
    cd backend
    pip install -r requirements.txt
    ```

2. **Train the models (first-time setup, and after scikit-learn updates):**
    ```bash
    python -m ml.train
    ```

    This trains every model whose dataset is present and saves it as a new version in `models/`, with a `metadata.json` that records the date, dataset and accuracy. The new version goes live right away. Add `--algorithm boosting` to use gradient boosting instead of logistic regression. To train only one, add `lab` or `survey`.

3. **Run FastAPI server:**
    ```bash
    uvicorn app.main:app --reload
    ```

4. **API will be available at:**
   `http://localhost:8000`

### Settings

`ALLOWED_ORIGINS` lists the sites that may call the API from a browser, separated by commas. It defaults to `http://localhost:3000`. Set it to your frontend's address when you deploy:

```bash
ALLOWED_ORIGINS=https://example.com uvicorn app.main:app
```

`GET /health` says whether the server is running, and which model versions are loaded. Hosting services can use it as a health check.

`ADMIN_PASSWORD` turns on the admin page. Without it, the page can't be used.

---

## Admin Page

Open `/admin` on the frontend to train a new version of a model, compare its accuracy with the live one, and choose which version visitors use. You can also pick the algorithm, and turn either way of estimating on or off for visitors.

1. Choose a password of 12 characters or more, and start the backend with it. Don't save it in the code.
    - **Docker:** put `ADMIN_PASSWORD=your-password` in a `.env` file next to `docker-compose.yml`
    - **Without Docker:** set `ADMIN_PASSWORD` in your terminal before you start `uvicorn`
2. Open `http://localhost:3000/admin` and sign in.

- A version trained here waits until you make it live. The first version of a model goes live by itself.
- Five wrong passwords block the login for 15 minutes. You are signed out after 8 hours, or when the backend restarts.
- When you deploy, use HTTPS so the password can't be read on the way, and run the backend with one worker.
- Old versions are kept until you delete their folder in `backend/models/<name>/versions/`.

---

## Model Accuracy

Check how good the models are on people they have not seen (5-fold cross-validation):

```bash
cd backend
python -m ml.evaluate
```

| Model | Cases found (recall) | Flagged people who have diabetes (precision) | Accuracy | ROC AUC |
|---|---|---|---|---|
| With lab results | 57.5% | 72.5% | 77.5% | 0.834 |
| Without a blood test | 77.2% | 30.8% | 72.7% | 0.823 |

Both use logistic regression. Gradient boosting is available with `--algorithm boosting`, for `ml.evaluate` and `ml.train`, but it does about the same here:

| Model, gradient boosting | Recall | Precision | Accuracy | ROC AUC |
|---|---|---|---|---|
| With lab results | 58.6% | 67.1% | 75.5% | 0.823 |
| Without a blood test | 79.0% | 30.1% | 71.5% | 0.824 |

Accuracy alone is misleading for the survey: always answering "no" would score 86%, and find nobody.

---

## Frontend Setup

1. **Install dependencies:**
    ```bash
    cd frontend
    npm install
    ```

2. **Run Nuxt development server:**
    ```bash
    npm run dev
    ```

3. **App will be available at:**  
   `http://localhost:3000`

---

## Docker (Optional)

- You can use the provided Dockerfiles to build and run both frontend and backend containers.
- Train the models once with `docker compose run --rm backend python -m ml.train`.
- Make sure to check `.dockerignore` files for optimized builds.

---

## Usage

1. Open the frontend in your browser.
2. Fill in the form with patient data.
3. Submit to get an estimated risk.
4. View your prediction history in the History tab/page.
5. Clear history if needed.

---

## Project Structure

```
diabetes-prediction/
├── backend/
│   ├── app/            # Web API: routes, request checks, settings
│   ├── ml/             # Models: one file each
│   │   ├── training/   # Trains and evaluates them
│   │   └── inference/  # Loads the live version, predicts and explains
│   ├── data/           # Datasets (not in git)
│   ├── models/         # Trained models and their training records (not in git)
│   ├── notebooks/      # Early exploration
│   └── tests/          # api/ and ml/
└── frontend/           # Nuxt 4 app: components, pages, stores
```

---

## Customization

- **Model:** Replace or retrain the ML model in the backend as needed.
- **UI:** Adjust Nuxt UI components, and the fields in `app/utils/models.ts`, to fit your data.
- **Persistence:** IndexedDB is used for local history; you can extend this for user accounts or remote storage.

---

## License

GPL

---

## Disclaimer

This project is intended for educational and demonstration purposes only.  
**It is not a medical device and should not be used for real medical diagnosis or treatment.**  
Always consult a qualified healthcare professional for medical advice.

---

## Acknowledgements

- [PIMA Diabetes Dataset](https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database)
- [CDC Diabetes Health Indicators](https://doi.org/10.24432/C53919)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Nuxt 4](https://nuxt.com/)
- [Nuxt UI](https://ui.nuxt.com/)