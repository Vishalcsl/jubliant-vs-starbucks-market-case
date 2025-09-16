import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def scrape_google_reviews(url, driver, max_scrolls=20):
    """
    Scrape reviews from a Google Maps business page.
    Returns a list of [Business, User, Date, Rating, Comment, Link]
    """

    driver.get(url)
    time.sleep(20)  # wait for the page to load
    wait = WebDriverWait(driver, 20)

    data = []

    try:
        # --- Get business name ---
        try:
            business_name = driver.find_element(By.CLASS_NAME, 'DUwDvf').text
        except:
            business_name = driver.title.split(" - ")[0]

        # --- Try clicking "All reviews" button ---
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
                return data

        print("✅ Clicked Reviews tab")
        
        time.sleep(20)

        # --- Find scrollable reviews container ---
        scrollable_div = driver.find_element(By.XPATH, '//div[@class="m6QErb DxyBCb kA9KIf dS8AEf XiKgde "]')

        # --- Keep scrolling until no new reviews ---
        last_height = 0
        scroll_count = 0
        while scroll_count < max_scrolls:
            driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_div)
            time.sleep(2)

            # Expand "More" on long comments
            more_buttons = driver.find_elements(By.XPATH, '//button[@class="w8nwRe kyuRq"]')
            for btn in more_buttons:
                try:
                    driver.execute_script("arguments[0].click();", btn)
                except:
                    pass

            new_height = driver.execute_script("return arguments[0].scrollHeight", scrollable_div)
            if new_height == last_height:
                print("✅ No more new reviews found, stopping scroll.")
                break

            last_height = new_height
            scroll_count += 1

        # --- Extract reviews ---
        reviews_xpath = '//div[contains(@class, "jftiEf")]'
        reviews = driver.find_elements(By.XPATH, reviews_xpath)

        for r in reviews:
            print(r)
            try:
                user = r.find_element(By.CLASS_NAME, 'd4r55').text
            except:
                user = "N/A"

            try:
                date = r.find_element(By.CLASS_NAME, 'rsqaWe').text
            except:
                date = "N/A"

            try:
                rating = r.find_element(By.CSS_SELECTOR, 'span[role="img"]').get_attribute("aria-label")
                rating_value = int(rating.split()[0]) if rating else None
            except:
                rating_value = None

            try:
                comment = r.find_element(By.CLASS_NAME, 'wiI7pd').text
            except:
                comment = ""

            data.append([business_name, user, date, rating_value, comment])

    except Exception as e:
        print(f"⚠️ Error scraping {url}: {e}")

    return data


def main():
    # --- Load links from a text file (one per line) ---
    with open("links_starbucks.txt", "r") as f:
        links = [line.strip() for line in f if line.strip()]

    print(f"Found {len(links)} links to scrape.")

    # --- Set up Selenium driver ---
    chrome_options = Options()
    # chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chromedriver_path="C:/Users/Lenovo/Downloads/set ups/chromedriver-win64/chromedriver.exe"
    driver = webdriver.Chrome(executable_path=chromedriver_path,options=chrome_options)

    all_data = []

    for link in links:
        print(f"🔎 Scraping: {link}")
        reviews = scrape_google_reviews(link, driver, max_scrolls=200)
        all_data.extend(reviews)
        print(f"✅ Collected {len(reviews)} reviews from {link}")

    driver.quit()

    # --- Save to Excel ---
    df = pd.DataFrame(all_data, columns=["Business", "User", "Date", "Rating", "Comment"])
    df.to_excel("all_reviews_starbucks.xlsx", index=False)
    print(f"📂 Saved {len(df)} total reviews into all_reviews.xlsx")


if __name__ == "__main__":
    main()
