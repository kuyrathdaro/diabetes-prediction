# 1. Use official Python image
FROM python:3.14-slim

# 2. Set working directory
WORKDIR /app

# 3. Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy all source code
COPY . .

# 5. Create required folders if they don't exist (for saved models)
RUN mkdir -p models data

# 6. Expose FastAPI port
EXPOSE 8000

# 7. Let Docker check that the server answers. The first start trains the models, so it may take a while.
HEALTHCHECK --start-period=180s --start-interval=2s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=5)"]

# 8. Update the database, train models that were never trained, then run the FastAPI app
CMD ["sh", "-c", "python -m ml.setup && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
