import os

# Sites allowed to call the API from a browser, separated by commas.
ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
    if origin.strip()
]

# Turns on the admin page. Keep it out of the code; 12 characters or more.
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
