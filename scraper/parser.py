from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException
import json
import os
from pathlib import Path
from utils.logger import logger

LAST_FILE = "data/last.json"


def load_last_unique():
    if not os.path.exists(LAST_FILE):
        return None
    try:
        with open(LAST_FILE, "r") as f:
            return json.load(f).get("last_unique")
    except Exception:
        return None


def save_last_unique(unique_key):
    path = Path(LAST_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    data = {"last_unique": unique_key}
    with open(tmp_path, "w") as f:
        json.dump(data, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, path)


def _find_news_items(driver):
    wait = WebDriverWait(driver, 20)
    # Prefer semantic containers
    try:
        items = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, "//article"))
        )
        if items:
            return items
    except Exception:
        pass
    try:
        items = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, "//div[contains(@role,'button') or contains(@role,'listitem')]"))
        )
        if items:
            return items
    except Exception:
        pass
    # Fallback to legacy class
    return driver.find_elements(By.CLASS_NAME, "sc-htoDjs")


def parse_data(driver):
    wait = WebDriverWait(driver, 20)

    initial_items = _find_news_items(driver)
    total = len(initial_items)
    logger.info("{count} news items found", count=total)

    last_unique = load_last_unique()
    logger.info("Previous unique key: {key}", key=last_unique)

    results = []

    max_items = min(10, total)
    for idx in range(max_items):
        try:
            # Re-acquire to avoid stale references
            items = _find_news_items(driver)
            if idx >= len(items):
                break
            item = items[idx]

            # Scroll into view to stabilize
            try:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", item)
            except Exception:
                pass

            # Source
            try:
                source_el = item.find_element(By.XPATH, ".//*[self::span or self::div][contains(., 'Reuters') or contains(., 'CNBC') or contains(., 'Bloomberg')]")
                source_text = source_el.text.strip()
            except Exception:
                try:
                    source_text = item.find_element(By.XPATH, ".//span|.//small").text.strip()
                except Exception:
                    source_text = ""

            # Tickers (retry on staleness)
            try:
                ticker_elements = item.find_elements(By.XPATH, ".//a[contains(@href,'/symbol/') or contains(@href,'/stock/')]|.//span[contains(translate(., 'abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),'NYSE') or contains(., '$')]")
                tickers = [t.text.strip() for t in ticker_elements if t.text.strip()]
            except StaleElementReferenceException:
                items = _find_news_items(driver)
                if idx >= len(items):
                    continue
                item = items[idx]
                ticker_elements = item.find_elements(By.XPATH, ".//a[contains(@href,'/symbol/') or contains(@href,'/stock/')]|.//span[contains(translate(., 'abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),'NYSE') or contains(., '$')]")
                tickers = [t.text.strip() for t in ticker_elements if t.text.strip()]

            # Extra
            try:
                extra_element = item.find_element(By.XPATH, ".//span[contains(text(), '+')]")
                extra_count = extra_element.text.strip()
            except Exception:
                extra_count = None

            if source_text in ["Reuters", "CNBC"]:
                results.append({
                    "source": source_text,
                    "tickers": tickers,
                    "extra": extra_count
                })
                continue

            # Open modal (retry on staleness)
            try:
                item.click()
            except StaleElementReferenceException:
                items = _find_news_items(driver)
                if idx >= len(items):
                    continue
                item = items[idx]
                item.click()

            modal = wait.until(
                EC.presence_of_element_located((By.XPATH, "//dialog|//div[contains(@role,'dialog') or contains(@class,'modal')][.//h1 or .//h2]"))
            )

            # Title
            try:
                title_el = modal.find_element(By.XPATH, ".//h1|.//h2")
                title = title_el.text.strip()
            except Exception:
                title = ""

            # Time
            try:
                time_el = modal.find_element(By.XPATH, ".//time|.//*[contains(@class,'time') or contains(@class,'date')]")
                time_text = time_el.text.strip()
            except Exception:
                time_text = ""

            paragraphs = modal.find_elements(By.TAG_NAME, "p")
            content = "\n".join([p.text for p in paragraphs if p.text.strip()])

            results.append({
                "source": source_text,
                "tickers": tickers,
                "extra": extra_count,
                "title": title,
                "time": time_text,
                "content": content,
            })

            # Close modal and wait staleness
            try:
                close_btn = modal.find_element(By.XPATH, ".//button[contains(@class,'close') or contains(., 'Close') or contains(., 'Yopish')]")
                close_btn.click()
                try:
                    WebDriverWait(driver, 10).until(EC.staleness_of(modal))
                except Exception:
                    pass
            except Exception:
                try:
                    driver.execute_script("document.activeElement && document.activeElement.blur();")
                except Exception:
                    pass

            unique_key = f"{source_text}-{title}-{time_text}".strip()

            if last_unique and unique_key == last_unique:
                logger.info("Reached previously scraped item; stopping.")
                break

            if idx == 0:
                save_last_unique(unique_key)

        except Exception as e:
            logger.error("Parsing error: {e}", e=str(e))
            continue

    return results
