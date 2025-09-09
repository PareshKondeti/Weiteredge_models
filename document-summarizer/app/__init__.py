import os

# Centralized configuration
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", str(10 * 1024 * 1024)))  # 10MB
SUPPORTED_LANGUAGES = os.getenv("SUPPORTED_LANGUAGES", "en,hi,ta,bn").split(",")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "facebook/bart-large-cnn")
SECRET_KEY = os.getenv("SECRET_KEY", "dev_secret")


