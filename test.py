from scraper.driver import get_driver

driver = get_driver()
driver.get("https://google.com")

print("Title:", driver.title)

driver.quit()
