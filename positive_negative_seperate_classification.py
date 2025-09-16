import pandas as pd
import re
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from nltk.corpus import opinion_lexicon
from nltk.tokenize import word_tokenize
import nltk

# Download required NLTK resources (only first run)
nltk.download("opinion_lexicon")
nltk.download("punkt")

def clean_text(text):
    """Lowercase, remove punctuation & numbers."""
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)  # keep only letters
    return text

def analyze_reviews(file_path="all_reviews.xlsx"):
    # Load Excel
    df = pd.read_excel(file_path)

    # Ensure Comment column exists
    if "Comment" not in df.columns:
        raise ValueError("❌ 'Comment' column not found in Excel file")

    comments = df["Comment"].dropna().astype(str).tolist()
    comments_text = " ".join([clean_text(c) for c in comments])

    # Tokenize
    words = word_tokenize(comments_text)

    # Load positive and negative lexicons
    positive_words = set(opinion_lexicon.positive())
    negative_words = set(opinion_lexicon.negative())

    # Separate words
    pos_list = [w for w in words if w in positive_words]
    neg_list = [w for w in words if w in negative_words]

    # Count frequencies
    pos_freq = Counter(pos_list)
    neg_freq = Counter(neg_list)

    # --- Save frequency tables ---
    pd.DataFrame(pos_freq.most_common(), columns=["Word", "Frequency"]).to_excel("positive_words.xlsx", index=False)
    pd.DataFrame(neg_freq.most_common(), columns=["Word", "Frequency"]).to_excel("negative_words.xlsx", index=False)

    print(f"✅ Extracted {len(pos_freq)} unique positive words and {len(neg_freq)} unique negative words")

    # --- Generate word clouds ---
    if pos_freq:
        wc_pos = WordCloud(width=800, height=400, background_color="white", colormap="Greens").generate_from_frequencies(pos_freq)
        plt.figure(figsize=(10, 5))
        plt.imshow(wc_pos, interpolation="bilinear")
        plt.axis("off")
        plt.title("Positive Words Word Cloud", fontsize=16)
        plt.savefig("positive_wordcloud.png")
        plt.show()

    if neg_freq:
        wc_neg = WordCloud(width=800, height=400, background_color="white", colormap="Reds").generate_from_frequencies(neg_freq)
        plt.figure(figsize=(10, 5))
        plt.imshow(wc_neg, interpolation="bilinear")
        plt.axis("off")
        plt.title("Negative Words Word Cloud", fontsize=16)
        plt.savefig("negative_wordcloud.png")
        plt.show()


if __name__ == "__main__":
    analyze_reviews("./Starbucks/all_reviews_starbucks.xlsx")
