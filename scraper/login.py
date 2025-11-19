import json
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

COOKIE_FILE = "cookies.json"


# -------------------------------------------
# COOKIES SAQLASH
# -------------------------------------------
def save_cookies(driver):
    with open(COOKIE_FILE, "w") as f:
        json.dump(driver.get_cookies(), f)
    print("🍪 Cookies saqlandi.")


# -------------------------------------------
# COOKIES YUKLASH
# -------------------------------------------
def load_cookies(driver):
    try:
        with open(COOKIE_FILE, "r") as f:
            cookies = json.load(f)

        driver.get("https://newsfilter.io")
        time.sleep(2)

        for cookie in cookies:
            driver.add_cookie(cookie)

        driver.refresh()
        print("🍪 Cookies yuklandi → login shart emas!")
        return True

    except:
        print("Cookies yo‘q yoki buzilgan → qayta login qilamiz.")
        return False


# -------------------------------------------
# MODAL YOPISH 
# -------------------------------------------
# def close_modal_if_exists(driver, wait):
    try:
        modal = driver.find_element(By.CLASS_NAME, "cbsMce")
        print("Modal topildi → yopamiz...")
        driver.execute_script("arguments[0].remove();", modal)
        time.sleep(1)
        print("Modal o‘chirildi.")
    except:
        print("Modal yo‘q → yaxshi.")


# -------------------------------------------
# LOGIN FUNKSIYASI (COOKIES + LOGIN)
# -------------------------------------------
def login_with_credentials(driver, email, password):

    wait = WebDriverWait(driver, 20)

    # 1️⃣ Cookies orqali kirish
    if load_cookies(driver):
        # Cookies orqali Latest page ga o‘tamiz
        time.sleep(5)
        driver.get("https://newsfilter.io/latest/news")
        # close_modal_if_exists(driver, wait)
        # wait.until(EC.presence_of_element_located(
        #     (By.XPATH, "//h2[contains(text(),'Latest News')]")
        # ))
        print("Latest News tayyor (cookies orqali).")
        return driver

    # 2️⃣ Cookies yo‘q → Email bilan login qilamiz
    driver.get("https://newsfilter.io/login")

    # Email
    email_input = wait.until(
        EC.presence_of_element_located((By.XPATH, "//input[@name='email']"))
    )
    email_input.send_keys(email)

    # Password
    password_input = wait.until(
        EC.presence_of_element_located((By.XPATH, "//input[@name='password']"))
    )
    password_input.send_keys(password)

    # Log In tugmasi
    login_btn = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Log In')]"))
    )
    login_btn.click()

    print("Login bosildi... kutamiz")
    time.sleep(5)

    # Login bo'lgandan keyin cookies saqlaymiz
    save_cookies(driver)

    # Latest page ga o‘tamiz
    driver.get("https://newsfilter.io/latest/news")
    time.sleep(2)

    # Modal bo‘lsa → yopamiz
    # close_modal_if_exists(driver, wait)

    # Latest News yuklanishini kutish
    # wait.until(
    #     EC.presence_of_element_located((By.XPATH, "//h2[contains(text(),'Latest News')]"))
    # )
    print("Latest News tayyor (login orqali).")

    return driver
