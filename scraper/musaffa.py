import time
from selenium.webdriver.common.by import By
from scraper.musaffa_driver import get_musaffa_driver

musaffa_driver = None

def get_halal_status(ticker: str):
    global musaffa_driver

    if musaffa_driver is None:
        musaffa_driver = get_musaffa_driver()   # Musaffa uchun alohida Chrome

    url = f"https://musaffa.com/stock/{ticker}"
    print("Musaffa sahifasi ochilmoqda:", url)

    musaffa_driver.get(url)
    time.sleep(2)  # Angular yuklanishi uchun

    result = {
        "ticker": ticker,
        "status": None,
        "error": None
    }

    try:
        # STATUS elementini topamiz
        status_el = musaffa_driver.find_element(
            By.CSS_SELECTOR,
            "h5.status-text"
        )
        status = status_el.text.strip()

        print("STATUS TOPILDI:", status)

        result["status"] = status

    except Exception as e:
        print("STATUS TOPILMADI", e)
        result["error"] = "Status topilmadi"

    return result
