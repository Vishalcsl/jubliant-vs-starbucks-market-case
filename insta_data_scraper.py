import time
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


def login_instagram(driver, username, password):
    """Login into Instagram."""
    driver.get("https://www.instagram.com/accounts/login/")
    time.sleep(5)

    # Enter username
    user_input = driver.find_element(By.NAME, "username")
    user_input.send_keys(username)

    # Enter password
    pass_input = driver.find_element(By.NAME, "password")
    pass_input.send_keys(password)

    # Click login button
    login_btn = driver.find_element(By.XPATH, '//button[@type="submit"]')
    login_btn.click()

    time.sleep(7)  # wait for login + potential 2FA prompt


def scrape_instagram_profile(target_username, login_user, login_pass, output_file="instagram_data.xlsx", max_posts=20):
    # Setup Chrome
    options = Options()
    options.add_argument("--start-maximized")
    chromedriver_path="C:/Users/Lenovo/Downloads/set ups/chromedriver-win64/chromedriver.exe"
    driver = webdriver.Chrome(executable_path=chromedriver_path,options=options)

    # Step 1: Login
    login_instagram(driver, login_user, login_pass)
    print("✅ Logged in successfully")

    # Step 2: Open target profile
    url = f"https://www.instagram.com/{target_username}/"
    driver.get(url)
    time.sleep(5)

    # Scroll to load posts
    posts_seen = 0
    while posts_seen < max_posts:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        posts_seen = len(driver.find_elements(By.XPATH, '//a[contains(@href, "/p/")]'))

    # Parse profile page
    soup = BeautifulSoup(driver.page_source, "html.parser")

    # Followers & Posts count
    try:
        counts = [stat.get_text() for stat in soup.find_all("span", class_="_ac2a")]
    except:
        counts = []

    posts_count = counts[0] if counts else "N/A"
    followers = counts[1] if len(counts) > 1 else "N/A"

    print(f"Followers: {followers}")
    print(f"Number of Posts: {posts_count}")

    # --- Extract posts ---
    posts_data = []
    posts = driver.find_elements(By.XPATH, '//a[contains(@href, "/p/")]')
    post_links = [p.get_attribute("href") for p in posts][:max_posts]

    for link in post_links:
        driver.get(link)
        time.sleep(3)
        post_soup = BeautifulSoup(driver.page_source, "html.parser")

        # Caption
        try:
            caption = post_soup.find("div", {"class": "_a9zs"}).get_text()
        except:
            caption = ""

        # Likes (if available)
        try:
            likes = post_soup.find("span", {"class": "_aacl _aacn _aacw _aacx _aad7 _aade"}).get_text()
        except:
            likes = "N/A"

        # Comments
        try:
            comments = len(post_soup.find_all("ul", {"class": "_a9ym"}))
        except:
            comments = "0"

        posts_data.append({
            "Post URL": link,
            "Caption": caption,
            "Likes": likes,
            "Comments Count": comments
        })

    driver.quit()

    # Save to Excel
    df = pd.DataFrame(posts_data)
    summary = pd.DataFrame([{"Username": target_username, "Followers": followers, "Number of Posts": posts_count}])

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Profile Summary", index=False)
        df.to_excel(writer, sheet_name="Posts Data", index=False)

    print(f"✅ Data saved to {output_file}")


if __name__ == "__main__":
    # Replace with your Instagram login credentials
    LOGIN_USER = "m_4_mishra"
    LOGIN_PASS = "Vishal#csl@6399"

    scrape_instagram_profile("dunkinindia", LOGIN_USER, LOGIN_PASS, "instagram_logged_in_data.xlsx", max_posts=10)
