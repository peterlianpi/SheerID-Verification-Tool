"""
Configuration settings for SheerID Verification Bot - PLATINUM EDITION
"""

import os

# Load environment variables from .env file if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Telegram Bot Token (Loaded from .env or environment)
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# SheerID API Settings
SHEERID_API_URL = "https://services.sheerid.com/rest/v2"
REFERRER_URL = "https://verify.sheerid.com/"

# Connection Settings
MAX_RETRIES = 3
REQUEST_TIMEOUT = 30  # seconds

# Verification Settings
AGE_MIN = 18
AGE_MAX = 24
COUNTRY = "US"

# Anti-Detect Settings
USE_PROXY = False
PROXY_URL = os.getenv("PROXY_URL", "")

# CAPTCHA Settings
CAPTCHA_API_KEY = os.getenv("CAPTCHA_API_KEY", "")

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = "bot_activity.log"

# Default Program ID for Google One / Gemini
DEFAULT_PROGRAM_ID = "67c8c14f5f17a83b745e3f82"
