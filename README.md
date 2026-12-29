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
    python -m app.train
    ```

    This trains every model whose dataset is present and saves it to `models/`. To train only one, add `lab` or `survey`.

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
- Train the models once with `docker compose run --rm backend python -m app.train`.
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
├── backend/         # FastAPI backend
│   ├── app/main.py
│   └── ...
├── frontend/        # Nuxt 4 frontend
│   ├── app/         # components, pages, stores
│   └── ...
└── README.md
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