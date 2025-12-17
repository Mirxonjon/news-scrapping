import os
import socket
import subprocess
import shutil
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from config.settings import (
    DRIVER_MODE,
    DEBUG_PORT,
    PROFILE_DIR,
    CHROME_PATH,
)
from utils.logger import logger


def _ensure_remote_chrome(debug_port: int, profile_dir: Path, chrome_path: str | None) -> None:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if s.connect_ex(("127.0.0.1", debug_port)) == 0:
            logger.info("Chrome remote-debug session detected on port {port}", port=debug_port)
            return
    except Exception:
        pass

    logger.info("Starting Chrome in remote-debug mode on port {port}", port=debug_port)

    profile_dir.mkdir(parents=True, exist_ok=True)

    candidate = chrome_path
    if not candidate:
        # PATH lookups (Linux/CI, sometimes Windows if added)
        candidate = (
            shutil.which("google-chrome")
            or shutil.which("google-chrome-stable")
            or shutil.which("chromium")
            or shutil.which("chromium-browser")
            or shutil.which("chrome")
            or shutil.which("chrome.exe")
        )

    if not candidate:
        # Platform-specific common locations
        import platform
        system = platform.system().lower()
        possible = []
        if system == "windows":
            possible = [
                r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                r"C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
            ]
        elif system == "darwin":  # macOS
            possible = [
                "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            ]
        else:  # linux
            possible = [
                "/usr/bin/google-chrome",
                "/usr/bin/google-chrome-stable",
                "/usr/bin/chromium",
                "/snap/bin/chromium",
            ]
        for p in possible:
            if Path(p).exists():
                candidate = p
                break

    if not candidate:
        raise RuntimeError("Chrome browser executable not found. Set CHROME_PATH in .env or ensure Chrome/Chromium is installed.")

    subprocess.Popen([
        candidate,
        f"--remote-debugging-port={debug_port}",
        f"--user-data-dir={str(profile_dir)}",
    ])


def get_driver():
    """
    Driver creator with two modes controlled by .env DRIVER_MODE:
    - remote: connect to existing/new Chrome via debuggerAddress
    - headless: start standard headless Chrome
    """
    if DRIVER_MODE == "remote":
        _ensure_remote_chrome(DEBUG_PORT, Path(PROFILE_DIR), CHROME_PATH)
        options = Options()
        options.add_experimental_option("debuggerAddress", f"127.0.0.1:{DEBUG_PORT}")
        logger.info("Connecting to remote Chrome at 127.0.0.1:{port}", port=DEBUG_PORT)
        return webdriver.Chrome(options=options)

    # headless fallback
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    logger.info("Starting headless Chrome via Selenium")
    return webdriver.Chrome(options=options)
