from scraper.driver import get_driver
from scraper.login import login_with_credentials
from scraper.parser import parse_data
from scraper.musaffa import get_halal_status
from config.settings import EMAIL, PASSWORD


def scrape():
    driver = get_driver()

    # LOGIN via Google
    login_with_credentials(driver, EMAIL, PASSWORD)

    driver.get("https://newsfilter.io/latest/news")

    # Scrap qilish
    data = parse_data(driver)

    for item in data:
        tickers = item.get("tickers", [])

        # ❗ Ticker bo‘lmasa Musaffa scraperga kirmasin
        if not tickers:
            item["halal_status"] = []
            continue

        halal_results = []

        for t in tickers:
            try:
                status = get_halal_status(t)
                halal_results.append(status)
            except Exception as e:
                halal_results.append({
                    "ticker": t,
                    "error": str(e)
                })

        item["halal_status"] = halal_results


    driver.quit()
    return data

def scrape_halal(tickers: list):
    results = []
    for t in tickers:
        status = get_halal_status(t)
        results.append(status)
    return {"success": True, "results": results}



