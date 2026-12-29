# Diabetes Prediction

A full-stack web application for predicting diabetes using the PIMA Diabetes Dataset.  
This project features a FastAPI backend for machine learning inference and a Nuxt 4 frontend with IndexedDB-powered history, modern UI, and responsive design.

![Screenshot](assets/screenshot.png)

---

## Features

- **Frontend (Nuxt 4 + Nuxt UI + Pinia)**
  - User-friendly form for diabetes prediction input
  - Shows the estimated risk as a percentage, and what raised or lowered it
  - History of predictions stored locally in IndexedDB (even after reload)
  - Works on phones and desktops, in light and dark mode
  - Delete single history entries or clear them all

- **Backend (FastAPI)**
  - REST API for diabetes prediction
  - Uses a trained model on the PIMA Diabetes Dataset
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
1. Download the dataset:
Visit the Kaggle page for the [PIMA Diabetes Dataset](https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database) and download the diabetes.csv file.

1. Place the file:
Copy diabetes.csv into the backend/data/ folder (create the folder if it doesn't exist):

```bash
backend/data/diabetes.csv
```

---

## Backend Setup

1. **Install dependencies:**
    ```bash
    cd backend
    pip install -r requirements.txt
    ```

2. **Train the model (first-time setup, and after scikit-learn updates):**
    ```bash
    python -m app.train
    ```

    This needs `data/diabetes.csv` and saves the model to `models/`.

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
- Train the model once with `docker compose run --rm backend python -m app.train`.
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
- **UI:** Adjust Nuxt UI components, and the fields in `app/utils/fields.ts`, to fit your data.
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
- [FastAPI](https://fastapi.tiangolo.com/)
- [Nuxt 4](https://nuxt.com/)
- [Nuxt UI](https://ui.nuxt.com/)