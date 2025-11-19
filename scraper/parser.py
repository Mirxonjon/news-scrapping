from selenium.webdriver.common.by import By
import time
import json
import os

LAST_FILE = "data/last.json"

def load_last_unique():
    if not os.path.exists(LAST_FILE):
        return None
    try:
        with open(LAST_FILE, "r") as f:
            return json.load(f).get("last_unique")
    except:
        return None
    
def save_last_unique(unique_key):
    with open(LAST_FILE, "w") as f:
        json.dump({"last_unique": unique_key}, f)

def parse_data(driver):
    time.sleep(2)

    # Barcha yangilik elementlari
    items = driver.find_elements(By.CLASS_NAME, "sc-htoDjs")
    print(f"{len(items)} ta yangilik topildi")
    print(items)
    last_unique = load_last_unique()
    print("Oldingi unique:", last_unique)
    

    results = []

    for i in range(10):
        try:
            item = items[i]
            print(item)

            sourceNews = item.find_element(By.CLASS_NAME, "sc-fjdhpX") 
            source_text = sourceNews.text.strip()
            ticker_elements = item.find_elements(By.CLASS_NAME, "sc-bxivhb")
            tickers = [t.text for t in ticker_elements]   

            try:
                extra_element = item.find_element(By.XPATH, ".//span[contains(text(), '+')]")
                extra_count = extra_element.text    
            except:
                extra_count = None
            if source_text in ["Reuters", "CNBC"]:
                print("❌ Bu Reuters/CNBC → modal ochilmaydi, keyingisiga o'tamiz.")
                results.append({
                "source": source_text,
                "tickers": tickers,
                "extra": extra_count
                })
                continue
            # Scroll
            # driver.execute_script("arguments[0].scrollIntoView(true);", item)
            # time.sleep(0.4)

            # Click → modal ochiladi
            item.click()
            time.sleep(1)

            # # Modal
            modal = driver.find_element(By.CLASS_NAME, "hLMxMH")
            print(modal, 'modal')

            # # Title
            title = modal.find_element(By.TAG_NAME, "h1").text
            print(title, 'title')
            # # Time
            time_text = modal.find_element(By.CLASS_NAME, "lcQUil").text
            print(time_text, 'time_text')
            # # Source
            # source = modal.find_element(By.CLASS_NAME, "kgTLVl").text
            # print(source, 'source')

            # # Content
            paragraphs = modal.find_elements(By.TAG_NAME, "p")
            content = "\n".join([p.text for p in paragraphs])



            # # Link (bo‘lsa)
            # try:
            #     link = modal.find_element(By.TAG_NAME, "a").get_attribute("href")
            # except:
            #     link = None

            results.append({
                "source": source_text,
                "tickers": tickers,
                "extra": extra_count,
                "title": title,
                "time": time_text,
                "content": content
                
                })

            # # Modalni yopish
            close_btn = driver.find_element(By.CLASS_NAME, "sc-kIPQKe")
            # driver.execute_script("arguments[0].click();", close_btn)
            print(close_btn,'close_btn')
            close_btn.click()
            time.sleep(1)
            unique_key = f"{source_text}-{title}-{time_text}".strip()

            # Agar oldingi scrapingdagi malumot shu bo‘lsa → to‘xtaymiz
            if last_unique and unique_key == last_unique:
                print("⛔ Oldingi yangilikka yetdik → scraping to‘xtadi")
                break
            
            if i == 0:
                print(unique_key,"ohirgu" , i)
                save_last_unique(unique_key)

        except Exception as e:
            print("Xato:", e)
            continue
    # unique_key = f"{source_text}-{title}-{time_text}".strip()

    return results
