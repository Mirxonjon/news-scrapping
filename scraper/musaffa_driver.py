import subprocess
import socket
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

MUSAFFA_DEBUG_PORT = 9333
MUSAFFA_PROFILE = r"D:\selenium-musaffa-profile"

def open_musaffa_chrome_if_not_open():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if s.connect_ex(("127.0.0.1", MUSAFFA_DEBUG_PORT)) == 0:
            print("Musaffa Chrome allaqachon ochiq → sessiyaga ulaniladi.")
            return
    except:
        pass

    print("Musaffa Chrome yopiq → yangi remote Chrome ishga tushuryapmiz...")

    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

    subprocess.Popen([
        chrome_path,
        f"--remote-debugging-port={MUSAFFA_DEBUG_PORT}",
        f"--user-data-dir={MUSAFFA_PROFILE}",
    ])


def get_musaffa_driver():
    open_musaffa_chrome_if_not_open()

    options = Options()
    options.add_experimental_option("debuggerAddress", f"127.0.0.1:{MUSAFFA_DEBUG_PORT}")

    return webdriver.Chrome(options=options)
