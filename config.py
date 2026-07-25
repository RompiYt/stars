import os

BOT_TOKEN = "8859864304:AAGKH2Ob4sPs8QMo1Ej72yWjePcDVNtFzBg"

# Строка подключения к PostgreSQL
DB_DSN = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/stars_bot",
)
STAR_PRICE = 1.4
PACKAGES = [50, 100, 150, 250, 500, 1000, 2500]
MIN_STARS = 50
MAX_STARS = 100_000
