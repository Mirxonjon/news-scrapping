import os
import subprocess
import socket
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

DEBUG_PORT = 9222
PROFILE_PATH = r"D:\selenium-profile"   # D diskka o‘tkazilgan


def open_chrome_if_not_open():
    """
    Chrome yopiq bo‘lsa → remote-debug rejimda avtomatik ochadi.
    Chrome ochiq bo‘lsa → mavjud sessiyaga ulanadi.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if s.connect_ex(("127.0.0.1", DEBUG_PORT)) == 0:
            print("Chrome allaqachon ochiq → sessiyaga ulanmoqda.")
            return
    except:
        pass

    print("Chrome yopiq → remote-debug rejimda ishga tushiryapmiz...")

    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

    subprocess.Popen([
        chrome_path,
        f"--remote-debugging-port={DEBUG_PORT}",
        f"--user-data-dir={PROFILE_PATH}",
    ])


def get_driver():
    """
    Ochiq Chrome sessiyasiga ulanadi yoki avtomatik yangisini ochadi.
    """
    open_chrome_if_not_open()

    options = Options()
    options.add_experimental_option("debuggerAddress", f"127.0.0.1:{DEBUG_PORT}")

    return webdriver.Chrome(options=options)
