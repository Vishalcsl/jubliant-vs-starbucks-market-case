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

    # Save frequency tables
    pd.DataFrame(pos_freq.most_common(), columns=["Word", "Frequency"]).to_excel("positive_words.xlsx", index=False)
    pd.DataFrame(neg_freq.most_common(), columns=["Word", "Frequency"]).to_excel("negative_words.xlsx", index=False)

    # --- Sentiment Score ---
    total_pos = sum(pos_freq.values())
    total_neg = sum(neg_freq.values())
    total = total_pos + total_neg

    sentiment_score = (total_pos - total_neg) / total if total > 0 else 0

    print("📊 Sentiment Analysis Summary")
    print(f"Total Positive Words: {total_pos}")
    print(f"Total Negative Words: {total_neg}")
    print(f"Overall Sentiment Score: {sentiment_score:.2f}  (Range: -1=Negative, +1=Positive)")

    # Save summary to Excel
    summary = pd.DataFrame({
        "Metric": ["Total Positive Words", "Total Negative Words", "Overall Sentiment Score"],
        "Value": [total_pos, total_neg, sentiment_score]
    })
    summary.to_excel("sentiment_summary.xlsx", index=False)

    # --- Combined Word Cloud ---
    combined_freq = {**pos_freq, **neg_freq}  # merge dictionaries

    def color_func(word, font_size, position, orientation, random_state=None, **kwargs):
        if word in pos_freq:
            return "green"
        elif word in neg_freq:
            return "red"
        else:
            return "gray"

    wc_combined = WordCloud(width=1000, height=600, background_color="white").generate_from_frequencies(combined_freq)
    plt.figure(figsize=(12, 6))
    plt.imshow(wc_combined.recolor(color_func=color_func), interpolation="bilinear")
    plt.axis("off")
    plt.title("Combined Sentiment Word Cloud (Green=Positive, Red=Negative)", fontsize=16)
    plt.savefig("combined_wordcloud.png")
    plt.show()

if __name__ == "__main__":
    analyze_reviews("all_reviews_starbucks.xlsx")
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
    analyze_reviews("all_reviews.xlsx")