import requests
import pandas as pd

# ==== CONFIG ====
ACCESS_TOKEN = "IGAAa6VuWJF4hBZAE5OeXZAONGZAzbzFudDJhWnhuRjVTdVpLQjNLNy1GQklpUlpxdDZATeGxPdHZA1UF9LUElQeW5BZA3B6NXg5a2w4bk1uWGVRVkhKLUpoSWRsTEVIR1hDTExvOXE5dlhGbnd4MHJrakR0d3ZA4YWRVMlQyQlhlLWtPcwZDZD"
IG_BUSINESS_ACCOUNT_ID = "1893732241184648"  # the account you own
TARGET_USERNAME = "dunkinindia"  # the public Instagram account you want to analyze
OUTPUT_FILE = f"{TARGET_USERNAME}_insights.xlsx"

# ==== STEP 1: Business Discovery API request ====
url = f"https://graph.instagram.com/v23.0/{IG_BUSINESS_ACCOUNT_ID}"
params = {
    "fields": f"business_discovery.username({TARGET_USERNAME}){{username,followers_count,media_count,media{{id,caption,like_count,comments_count,timestamp}}}}",
    "access_token": ACCESS_TOKEN
}

response = requests.get(url, params=params)
data = response.json()

if "business_discovery" not in data:
    raise Exception(f"Error fetching data: {data}")

business_data = data["business_discovery"]

# ==== STEP 2: Extract followers/media count ====
followers_count = business_data.get("followers_count", 0)
media_count = business_data.get("media_count", 0)

print(f"Followers: {followers_count}")
print(f"Media Count: {media_count}")

# ==== STEP 3: Extract media insights ====
media_list = business_data.get("media", {}).get("data", [])

posts_data = []
for post in media_list:
    posts_data.append({
        "Post ID": post.get("id"),
        "Caption": post.get("caption"),
        "Likes": post.get("like_count"),
        "Comments": post.get("comments_count"),
        "Posted At": post.get("timestamp")
    })

# ==== STEP 4: Save to Excel ====
df = pd.DataFrame(posts_data)
summary_df = pd.DataFrame([{
    "Username": business_data.get("username"),
    "Followers": followers_count,
    "Media Count": media_count
}])

with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
    summary_df.to_excel(writer, sheet_name="Summary", index=False)
    df.to_excel(writer, sheet_name="Posts", index=False)

print(f"✅ Data saved to {OUTPUT_FILE}")
