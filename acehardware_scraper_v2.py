from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
import time
import json
import csv
import random

def create_driver():
    ua = UserAgent()
    chrome_options = Options()
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument(f"user-agent={ua.random}")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver

def fetch_api(driver, url):
    try:
        response = driver.execute_script("""
            return fetch(arguments[0])
                .then(res => res.json())
                .then(data => data);
        """, url)
        return response
    except Exception as e:
        time.sleep(random.uniform(5,10))
        return None

def parse_products(items):
    parsed = []
    for item in items:
        product_code = item.get("productCode", "")
        content = item.get("content", {})
        product_name = content.get("productName", "")
        product_full_desc = content.get("productFullDescription", "")
        images = content.get("productImages", [])
        image_url = "https:" + images[0].get("imageUrl", "") if images else ""
        price_info = item.get("price", {})
        regular_price = price_info.get("msrp", "")
        promo_price = price_info.get("price", "")
        product_url = f"https://www.acehardware.com/p/{product_code}"
        parsed.append({
            "productCode": product_code,
            "productName": product_name,
            "productFullDescription": product_full_desc,
            "imageUrl": image_url,
            "regularPrice": regular_price,
            "promoPrice": promo_price,
            "productUrl": product_url
        })
    return parsed

def write_to_csv(file, rows, columns):
    with open(file, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        for row in rows:
            writer.writerow(row)

def main():
    driver = create_driver()
    driver.get("https://www.acehardware.com/")
    time.sleep(5)

    csv_file = "ace_products.csv"
    csv_columns = ["productCode","productName","productFullDescription","imageUrl","regularPrice","promoPrice","productUrl"]
    with open(csv_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=csv_columns)
        writer.writeheader()

    base_api = "https://www.acehardware.com/api/commerce/catalog/storefront/productsearch/search?query=washing%20machine&filter=tenant~hide-from-search-flag%20ne%20Y&pageSize=30&startIndex={}"

    response = fetch_api(driver, base_api.format(0))
    if not response:
        driver.quit()
        return

    total_count = response.get("totalCount", 0)
    page_size = response.get("pageSize", 30)
    start_index = 0

    while start_index < total_count:
        response = fetch_api(driver, base_api.format(start_index))
        if response:
            items = response.get("items", [])
            parsed = parse_products(items)
            write_to_csv(csv_file, parsed, csv_columns)
            start_index += page_size
            time.sleep(random.uniform(0.5,1.5))
        else:
            time.sleep(random.uniform(1,2))

    driver.quit()
    print("Scraping completed! Data saved in ace_products.csv")

if __name__ == "__main__":
    main()
