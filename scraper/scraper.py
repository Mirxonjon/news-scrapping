from scraper.driver import get_driver
from scraper.login import login_with_credentials
from scraper.parser import parse_data
from config.settings import EMAIL, PASSWORD


def scrape():
    driver = get_driver()

    # LOGIN via Google
    login_with_credentials(driver, EMAIL, PASSWORD)

    driver.get("https://newsfilter.io/latest/news")

    # Scrap qilish
    data = parse_data(driver)

    driver.quit()
    return data
