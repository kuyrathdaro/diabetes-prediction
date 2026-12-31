# Diabetes Prediction

A full-stack web application for estimating diabetes risk, using the PIMA Diabetes Dataset or answers from NHANES, a CDC health survey.  
This project features a FastAPI backend for machine learning inference and a Nuxt 4 frontend with IndexedDB-powered history, modern UI, and responsive design.

![The app in use: an example is filled in and estimated with lab results, a slider shows a lower glucose, then the same without a blood test and for the next 10 years, and last in dark mode](assets/demo.gif)

---

## Features

- **Frontend (Nuxt 4 + Nuxt UI + Pinia)**
  - Three ways to estimate: with lab results, with ten questions and no blood test, or for the next 10 years
  - Shows the estimated risk as a percentage, and what raised or lowered it
  - "What if" sliders, to see how the estimate reacts to another BMI or glucose
  - "Try an example" fills in a random sample, to test each form with one tap
  - BMI calculator, from height and weight in metric or US units
  - History of predictions stored locally in IndexedDB (even after reload)
  - Works on phones and desktops, in light and dark mode
  - Delete single history entries or clear them all
  - Password-protected admin page to train, compare and switch model versions

- **Backend (FastAPI)**
  - REST API for diabetes prediction
  - Two models: PIMA lab results, and NHANES, a CDC survey that also tests blood (2007 to 2018)
  - Handles input validation and error reporting

---

## Which Option Suits Whom

The app shows this below the options too.

| Option | What it tells you | Suits | Suits less |
|---|---|---|---|
| With lab results | Chance of having diabetes now | Women from 21 with the result of a 2-hour glucose tolerance test | Men, and women from 60 |
| Without a blood test | Chance of having diabetes now, also without knowing it | Men and women from 20 without lab results | Adults under 35, and people outside the US |
| In the next 10 years | Chance of getting type 2 diabetes within 10 years | Men and women from 35 to 64 without diabetes | Younger and older people, and people outside Finland |

None of them is meant for children, during pregnancy, or for people who already know they have diabetes. Only a doctor and a blood test can tell whether someone has diabetes. Every result says so, and links to a page on when to see one.

---

## How It Works

### The parts

```mermaid
flowchart TB
    visitor([Visitor]) --> form
    admin([Admin]) --> adminpage

    subgraph browser [Browser: Nuxt 4]
        history[(History<br/>IndexedDB)]
        form[Form and result]
        adminpage[Admin page]
        form --> history
    end

    subgraph server [Server: FastAPI]
        api[Predictions<br/>open to everyone]
        adminapi[Admin<br/>password needed]
        live[Live models<br/>kept in memory]
        training[Training<br/>scikit-learn]
        api --> live
        adminapi --> training
    end

    subgraph storage [Storage]
        files[(Model files)]
        db[(Postgres<br/>versions, settings, counts)]
        data[(Datasets<br/>Pima and NHANES)]
    end

    form <-- "health values, estimate" --> api
    adminpage --> adminapi
    api -- count --> db
    adminapi -- settings --> db
    files --> live
    training -- new version --> files
    training -- accuracy --> db
    data --> training
```

The server forgets the health values after the estimate. Only the visitor's own browser keeps them.

### From the form to the result

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 300}}}%%
flowchart TB
    lab[With lab results<br/>8 health values] --> check
    survey[Without a blood test<br/>10 answers] --> check
    check[Check the values] --> algorithm{Algorithm of the<br/>live version}

    algorithm -- default --> logistic[<b>Logistic regression</b><br/>gives each value a weight,<br/>adds them up]
    algorithm -- alternative --> boosting[<b>Gradient boosting</b><br/>adds up 100 small<br/>decision trees]
    logistic --> percent
    boosting --> percent
    percent[Risk from 0 to 100%] --> rule{Is that high?}

    rule -- "lab: 35% or more<br/>survey: 12% or more" --> higher[Higher risk]
    rule -- "survey: twice the<br/>average for the age" --> age[High for your age]
    rule -- otherwise --> lower[Lower risk]

    higher --> result
    age --> result
    lower --> result
    result[Result, with what raised or lowered it<br/><i>an estimate, not a diagnosis</i>]
```

### The next 10 years

The two models above estimate whether someone has diabetes now. The third option estimates the chance of getting type 2 diabetes in the next 10 years, with [FINDRISC](https://doi.org/10.2337/diacare.26.3.725), a published Finnish test. It is not a trained model: each answer gives points, and the total gives the risk. The browser adds them up, so these answers never reach the server.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 300}}}%%
flowchart LR
    answers[9 answers] --> points[Add up the points<br/>0 to 26]
    points -- 0 to 6 --> low[Low: 1%]
    points -- 7 to 11 --> slight[Slightly raised: 4%]
    points -- 12 to 14 --> moderate[Moderate: 17%]
    points -- 15 to 20 --> high[High: 33%]
    points -- 21 or more --> very[Very high: 50%]
```

The researchers followed Finns aged 35 to 64 without diabetes medicine, so it may fit other people less well. It isn't meant for people who already have diabetes. The admin page doesn't control this option, because there is nothing to train or switch.

The model with lab results learned from the Pima dataset, the one without a blood test from NHANES, a CDC survey. The weights of logistic regression also explain its results. For gradient boosting, Shapley values do: they measure how much each value moved the estimate.

### Training and going live

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 300}}}%%
flowchart TB
    data[(Dataset)] --> folds[Split the people into 5 parts]
    folds --> test[Train on 4 parts, test on the fifth<br/>5 times, so everyone is tested once]
    test --> scores[Accuracy, overall and by group]
    data --> final[Train the final model on everyone]
    scores --> version
    final --> version[(New version)]
    version --> compare{Admin compares it<br/>with the live version}
    compare -- better --> live[Make live for visitors]
    compare -- not better --> keep[Keep it, but don't use it]
```

The very first version goes live by itself, and so does every version trained with `python -m ml.train`. The admin can switch back to an older version at any time.

---

## Tech Stack

- **Frontend:** Nuxt 4, Nuxt UI, Pinia, IndexedDB (via idb), TypeScript
- **Backend:** FastAPI, Python, scikit-learn, PostgreSQL (SQLAlchemy, Alembic)
- **Other:** Docker support, modern best practices

---

## Getting Started

### Prerequisites

- Node.js 24 LTS (22.22.3 or newer also works)
- Python 3.14
- PostgreSQL 16 or newer

Or only Docker, which brings all of these with it.

---

## Quick Start with Docker

1. Copy `.env.example` to `.env`, and choose a `POSTGRES_PASSWORD` and an `ADMIN_PASSWORD` (12 characters or more).
2. Save the datasets as described below. To try the app without them, set `DEMO=1` in `.env` instead: it then uses made-up data, and says so on every estimate.
3. Start everything:
    ```bash
    docker compose up --build
    ```
4. Open `http://localhost:3000` for the app, and `http://localhost:3000/admin` for the admin page.

The first start creates the database and trains the models. Demo mode keeps its models and records apart from the real ones, so you can switch between them.

- **Port 5432 is taken:** set `POSTGRES_PORT` in `.env` to another number.
- **Run the tests:** `docker compose exec backend python -m pytest`
- **Stop:** `docker compose down`. Your data is kept. Adding `-v` deletes the database: the app then rebuilds the list of versions from `backend/models/`, but the activity and counts are gone, and you should check on the admin page which version is live.
- **Changing `POSTGRES_PASSWORD` later** has no effect on a database that already exists.

---

## Dataset Setup

The app has two models, each with its own dataset in `backend/data/`:

| Model | Dataset | File |
|---|---|---|
| With lab results | [PIMA Diabetes Dataset](https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database) | `backend/data/diabetes.csv` |
| Without a blood test | [NHANES](https://wwwn.cdc.gov/nchs/nhanes/), 2007 to 2018 | `backend/data/nhanes.csv`, made by the command below |

Save the first file yourself. The CDC publishes NHANES as many separate files, so a command downloads them (about 140 MB) and makes one small file:

```bash
docker compose run --rm --no-deps --build backend python -m ml.nhanes   # with Docker
cd backend && python -m ml.nhanes                                       # without Docker
```

**Updating from a release that used `cdc_diabetes.csv`:** your live version keeps working, with its own nine questions. Run the command above, train **Without a blood test** on the admin page, and make the new version live. The form then asks its tenth question. You can switch back, but not train on `cdc_diabetes.csv` any more.

---

## Backend Setup

1. **Install dependencies:**
    ```bash
    cd backend
    pip install -r requirements.txt
    ```

2. **Point it at Postgres.** Create an empty database, then set its address in the same terminal:
    ```bash
    export DATABASE_URL=postgresql://user:password@localhost:5432/diabetes      # Mac, Linux
    $env:DATABASE_URL="postgresql://user:password@localhost:5432/diabetes"      # Windows PowerShell
    ```

3. **Create the tables and train the models:**
    ```bash
    python -m ml.setup
    ```

    This trains each model that was never trained and whose dataset is present, and adds versions that an earlier release saved. It is safe to run again. Set `DEMO=1` first to use made-up data.

    To train again, for example after a scikit-learn update, run `python -m ml.train`. The new version goes live right away. Add `--algorithm boosting` to use gradient boosting instead of logistic regression. To train only one, add `lab` or `survey`.

4. **Run FastAPI server:**
    ```bash
    uvicorn app.main:app --reload
    ```

5. **API will be available at:**
   `http://localhost:8000`

### Settings

`DATABASE_URL` is the address of the Postgres database, and is required. The backend updates the tables when it starts.

`ALLOWED_ORIGINS` lists the sites that may call the API from a browser, separated by commas. It defaults to `http://localhost:3000`. Set it to your frontend's address when you deploy:

```bash
ALLOWED_ORIGINS=https://example.com uvicorn app.main:app
```

`GET /health` says whether the server is running, whether the database answers, and which model versions are loaded. Hosting services can use it as a health check.

`ADMIN_PASSWORD` turns on the admin page. Without it, the page can't be used.

---

## Admin Page

Open `/admin` on the frontend to train a new version of a model, compare its accuracy with the live one, and choose which version visitors use. You can also pick the algorithm, and turn either way of estimating on or off for visitors, and see recent activity and how many estimates were made each day.

1. Choose a password of 12 characters or more, and start the backend with it. Don't save it in the code.
    - **Docker:** put `ADMIN_PASSWORD=your-password` in a `.env` file next to `docker-compose.yml`
    - **Without Docker:** set `ADMIN_PASSWORD` in your terminal before you start `uvicorn`
2. Open `http://localhost:3000/admin` and sign in.

- A version trained here waits until you make it live. The first version of a model goes live by itself.
- Five wrong passwords block the login for 15 minutes. You are signed out after 8 hours, or when you change the password.
- When you deploy, use HTTPS so the password can't be read on the way, and run the backend with one worker.
- Old versions are kept until you delete their folder in `backend/models/<name>/versions/`. Never delete the live one.

---

## Tests

GitHub runs every check below on each pull request, and once a week to catch newly found vulnerabilities. See `.github/workflows/checks.yml`.

- **Backend tests:** `cd backend && python -m pytest`
- **Browser tests:** they use the app like a visitor and an admin, on a desktop and a phone screen. They train models and switch versions, so they only run against demo mode.
    1. Set `DEMO=1` and an `ADMIN_PASSWORD` in `.env`, then run `docker compose up --build`
    2. In another terminal:
        ```bash
        cd frontend
        npm install
        npx playwright install chromium                # only the first time
        ADMIN_PASSWORD=your-password npm run e2e       # Mac, Linux
        $env:ADMIN_PASSWORD="your-password"; npm run e2e   # Windows PowerShell
        ```

---

## Model Accuracy

Check how good the models are on people they have not seen (5-fold cross-validation):

```bash
cd backend
python -m ml.evaluate
```

| Model | Cases found (recall) | Flagged people who have diabetes (precision) | Accuracy | ROC AUC |
|---|---|---|---|---|
| With lab results | 72.8% | 63.6% | 75.8% | 0.834 |
| Without a blood test | 83.4% | 32.4% | 68.2% | 0.841 |

Both use logistic regression. Gradient boosting is available with `--algorithm boosting`, for `ml.evaluate` and `ml.train`, but it does about the same here:

| Model, gradient boosting | Recall | Precision | Accuracy | ROC AUC |
|---|---|---|---|---|
| With lab results | 73.5% | 62.9% | 75.5% | 0.823 |
| Without a blood test | 84.4% | 32.5% | 68.2% | 0.840 |

The lab model counts a risk of 35% or more as higher. At 50%, it was right slightly more often (77.5%), but found only 57.5% of the people with diabetes.

### By age and sex

A good overall score can hide a group that a model often gets wrong. `python -m ml.evaluate` and the admin page (**Accuracy by group**) show this for every version. With logistic regression:

| Without a blood test | People with diabetes | Cases found | Flagged people who have diabetes |
|---|---|---|---|
| 20 to 34 | 187 | 57.8% | 7.3% |
| 35 to 49 | 782 | 63.7% | 27.0% |
| 50 to 64 | 1,938 | 85.4% | 36.2% |
| 65 to 79 | 1,737 | 92.1% | 39.5% |
| 80 and over | 506 | 86.2% | 32.7% |
| Men | 2,655 | 84.3% | 32.8% |
| Women | 2,495 | 82.5% | 32.0% |

| With lab results | People with diabetes | Cases found | Flagged people who have diabetes |
|---|---|---|---|
| Under 30 | 84 | 64.3% | 60.7% |
| 30 to 39 | 76 | 72.4% | 68.8% |
| 40 to 49 | 65 | 76.9% | 68.5% |
| 50 and over | 43 | 83.7% | 54.5% |

- **The survey model compares people with others of their age.** Diabetes is rare in young adults, so they seldom reach the cut-off of 12%. Twice the average for their age therefore counts as higher too, and the app then says "High for your age". This finds more cases under 50, but also gives more false alarms there.
- The lab study has only women, and only 9 people with diabetes aged 60 or older. It says nothing about men, and little about older people.

### Reading the numbers

Accuracy alone is misleading for the survey: always answering "no" would score 83%, and find nobody.

NHANES asks some groups more often, such as older people. The model corrects for that, so its percentages fit US adults. The tables count every person in the dataset once.

### Why NHANES

Until this release, the model without a blood test learned from a CDC phone survey (253,680 people), where people who have diabetes without knowing it count as healthy. Both models, tested on the same 30,919 people of NHANES:

| | Phone survey model | NHANES model |
|---|---|---|
| Cases found | 75.7% | **83.4%** |
| Flagged people who have diabetes | 32.1% | 32.4% |
| People without diabetes who are flagged | 32.0% | 34.8% |
| Accuracy | 69.3% | 68.2% |
| ROC AUC | 0.820 | **0.841** |

- With the same number of people flagged, the new model finds 82.7% of cases, and the old one 75.7%.
- ROC AUC is better in every age group. From 20 to 34 it finds slightly fewer cases (57.8% instead of 62.0%), with fewer false alarms (18.8% instead of 21.2%).
- Most of the gain comes from one new question: whether a parent, brother or sister has diabetes.
- The comparison slightly favours the new model, because it learned from other people of the same survey.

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

## What Is Stored Where

| What | Where |
|---|---|
| Model versions and their accuracy, which one is live, what visitors see, admin sign-ins, activity, estimates per day | Postgres |
| The trained models themselves | `backend/models/` |
| Visitors' health values and history | Only in their own browser, never on the server |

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
│   ├── db/             # Postgres: tables, migrations and queries
│   ├── ml/             # Models: one file each
│   │   ├── training/   # Trains and evaluates them
│   │   └── inference/  # Loads the live version, predicts and explains
│   ├── data/           # Datasets (not in git)
│   ├── models/         # Trained models and their training records (not in git)
│   ├── notebooks/      # Early exploration
│   └── tests/          # api/, db/ and ml/
└── frontend/           # Nuxt 4 app: components, pages, stores
```

---

## Customization

- **Model:** Replace or retrain the ML model in the backend as needed.
- **UI:** Adjust Nuxt UI components, and the fields in `app/utils/models.ts`, to fit your data.
- **Persistence:** IndexedDB is used for local history; you can extend this for user accounts or remote storage.

---

## Before You Put It Online

Running the app on your own computer is one thing. Offering it to the public brings rules that depend on the country. This is a starting point, not legal advice:

- **Medical devices:** software that estimates the risk of a disease can count as a medical device, whatever its disclaimer says. In the EU, what the app is meant to do decides ([guidance MDCG 2019-11](https://health.ec.europa.eu/document/download/b45335c5-1679-4c71-a91c-fc7a4d37f12b_en)), and that can include the 10-year test. In the US, see the FDA's [policy for software functions](https://www.fda.gov/media/80958/download).
- **Health data:** in the EU and UK, health values need a stronger legal basis, such as explicit consent, and visitors must learn who runs the site. Set `CONTACT` in `.env` (or `NUXT_PUBLIC_CONTACT`) to show a contact on the privacy page. The forms already ask for consent before anything is sent, once per visit. It isn't recorded, because the server keeps nothing about visitors. Ask your lawyer whether that is enough where you are.
- **Liability:** the terms limit it as far as the law allows. In many countries, no terms can exclude it for injury caused by negligence.
- **CDC content:** the page on when to see a doctor names the CDC as its source and says that it doesn't endorse the app, as [its rules](https://www.cdc.gov/other/agencymaterials.html) ask. Never use its logo. Compare the page with the CDC's once a year.

Ask a lawyer to check the terms and the privacy page, and a health professional to read the medical text.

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
- [NHANES](https://www.cdc.gov/nchs/nhanes/), National Center for Health Statistics, CDC
- FINDRISC by Jaana Lindström and Jaakko Tuomilehto: [The Diabetes Risk Score, Diabetes Care 2003](https://doi.org/10.2337/diacare.26.3.725)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Nuxt 4](https://nuxt.com/)
- [Nuxt UI](https://ui.nuxt.com/)