import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Auth
EMAIL = os.getenv("EMAIL", "")
PASSWORD = os.getenv("PASSWORD", "")

# Driver config
DRIVER_MODE = os.getenv("DRIVER_MODE", "remote").lower()  # remote | headless
DEBUG_PORT = int(os.getenv("DEBUG_PORT", "9222"))
PROFILE_DIR = os.getenv("PROFILE_DIR", ".selenium/profile")
CHROME_PATH = os.getenv("CHROME_PATH")  # optional

# Musaffa driver config
MUSAFFA_DEBUG_PORT = int(os.getenv("MUSAFFA_DEBUG_PORT", "9333"))
MUSAFFA_PROFILE_DIR = os.getenv("MUSAFFA_PROFILE_DIR", ".selenium/musaffa")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Derived/paths ensure creation by callers when needed
Path(PROFILE_DIR).parent.mkdir(parents=True, exist_ok=True)
Path(MUSAFFA_PROFILE_DIR).parent.mkdir(parents=True, exist_ok=True)
