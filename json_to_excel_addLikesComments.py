import json
import pandas as pd

# ==== CONFIG ====
INPUT_FILE = "dataset_instagram-scraper_dunkin.json"   # your JSON file
OUTPUT_FILE = "dataset_instagram-scraper_dunkin.xlsx"  # Excel output

# ==== STEP 1: Load JSON ====
with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# Ensure data is in list format (for multiple posts)
if isinstance(data, dict):
    data = [data]

# ==== STEP 2: Convert to DataFrame ====
df = pd.DataFrame(data)

# ==== STEP 3: Add new column (likes + comments) ====
df["likes_plus_comments"] = df["likesCount"] + df["commentsCount"]

# ==== STEP 4: Save to Excel ====
df.to_excel(OUTPUT_FILE, index=False)

print(f"✅ Data saved to {OUTPUT_FILE}")
