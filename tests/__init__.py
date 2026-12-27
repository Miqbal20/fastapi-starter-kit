import os

# Set before the app is imported; these override any local .env.
os.environ.update(
    JWT_SECRET="test-only-secret-that-is-long-enough-for-hs256",
    DB_ENGINE="sqlite",
    SQLITE_URL="sqlite://",
    LOG_FILE="",
    DEBUG="false",
    CORS_ORIGINS="[]",
    LOGIN_MAX_ATTEMPTS="5",
    LOGIN_MAX_ATTEMPTS_PER_IP="20",
    REGISTER_MAX_ATTEMPTS_PER_IP="10",
)
