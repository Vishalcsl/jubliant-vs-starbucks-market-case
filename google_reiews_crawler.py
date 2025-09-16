import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def find_scrollable_div(driver):
    """Find the first scrollable div on the page (reviews container)."""
    divs = driver.find_elements(By.TAG_NAME, "div")
    for div in divs:
        try:
            scroll_height = driver.execute_script("return arguments[0].scrollHeight", div)
            client_height = driver.execute_script("return arguments[0].clientHeight", div)
            if scroll_height > client_height and client_height > 0:
                return div
        except:
            continue
    return None


def scrape_google_reviews(url, output_file="reviews.xlsx", max_scrolls=50):
    options = Options()
    options.add_argument("--start-maximized")
    chromedriver_path="C:/Users/Lenovo/Downloads/set ups/chromedriver-win64/chromedriver.exe"
    driver = webdriver.Chrome(executable_path=chromedriver_path,options=options)

    driver.get(url)
    wait = WebDriverWait(driver, 15)

    # --- Step 1: Click the Reviews Tab ---
    try:
        # works for many pages
        reviews_tab = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'reviews') or contains(., 'Reviews')]"))
        )
        reviews_tab.click()
    except:
        try:
            # fallback: sometimes it's a span or a[href]
            reviews_tab = wait.until(
                EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'reviews') or contains(text(), 'Reviews')]"))
            )
            reviews_tab.click()
        except Exception as e:
            print("❌ Could not click Reviews tab:", e)
            driver.quit()
            return

    print("✅ Clicked Reviews tab")
    time.sleep(3)

    # --- Step 2: Detect scrollable reviews div ---
    scrollable_div = find_scrollable_div(driver)
    if not scrollable_div:
        print("❌ Could not find scrollable div")
        driver.quit()
        return
    print("✅ Found scrollable reviews div")

    # --- Step 3: Scroll until all reviews load ---
    last_height = driver.execute_script("return arguments[0].scrollHeight", scrollable_div)
    scroll_count = 0

    while scroll_count < max_scrolls:
        driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_div)
        time.sleep(2)

        # Expand "More" buttons in long comments
        more_buttons = driver.find_elements(By.XPATH, '//button[@class="w8nwRe kyuRq"]')
        for btn in more_buttons:
            try:
                driver.execute_script("arguments[0].click();", btn)
            except:
                pass

        new_height = driver.execute_script("return arguments[0].scrollHeight", scrollable_div)
        if new_height == last_height:
            print("✅ No more new reviews, scrolling stopped")
            break

        last_height = new_height
        scroll_count += 1

    # --- Step 4: Extract reviews ---
    reviews_data = []
    reviews = driver.find_elements(By.XPATH, '//div[@class="jftiEf fontBodyMedium"]')

    for review in reviews:
        try:
            user = review.find_element(By.XPATH, './/div[@class="d4r55"]').text
        except:
            user = "N/A"

        try:
            date = review.find_element(By.XPATH, './/span[@class="rsqaWe"]').text
        except:
            date = "N/A"

        try:
            rating = review.find_element(By.XPATH, './/span[contains(@aria-label, "star rating")]').get_attribute("aria-label")
        except:
            rating = "N/A"

        try:
            comment = review.find_element(By.XPATH, './/span[@class="wiI7pd"]').text
        except:
            comment = ""

        reviews_data.append({
            "User": user,
            "Date": date,
            "Rating": rating,
            "Comment": comment
        })

    driver.quit()

    # --- Step 5: Save to Excel ---
    df = pd.DataFrame(reviews_data)
    df.to_excel(output_file, index=False)
    print(f"✅ Extracted {len(df)} reviews and saved to {output_file}")


if __name__ == "__main__":
    scrape_google_reviews("https://maps.app.goo.gl/KFA7rBRiZ1F1kK2x7")
