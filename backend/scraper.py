import os
import requests
import pandas as pd
from bs4 import BeautifulSoup
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

CSV_FILE = os.path.join(DATA_DIR, "sentiment_results.csv")

analyzer = SentimentIntensityAnalyzer()


# Website Scraping
def scrape_website(url):

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    paragraphs = []

    for paragraph in soup.find_all("p"):

        text = paragraph.get_text(" ", strip=True)

        if len(text) > 30:
            paragraphs.append(text)

    return {
        "url": url,
        "paragraphs": paragraphs
    }


# Sentiment Analysis
def analyze_sentiment(text):

    score = analyzer.polarity_scores(str(text))["compound"]

    if score >= 0.05:
        return "Positive"

    elif score <= -0.05:
        return "Negative"

    return "Neutral"


# Save Data to CSV
def save_to_csv(articles):

    os.makedirs(DATA_DIR, exist_ok=True)

    paragraphs = articles.get("paragraphs", [])

    records = []

    for paragraph in paragraphs:

        sentiment = analyze_sentiment(paragraph)

        records.append({
            "URL": articles.get("url", ""),
            "Paragraph": paragraph,
            "Sentiment": sentiment
        })

    if not records:
        return

    df = pd.DataFrame(records)

    if os.path.exists(CSV_FILE):

        df.to_csv(
            CSV_FILE,
            mode="a",
            header=False,
            index=False,
            encoding="utf-8"
        )

    else:

        df.to_csv(
            CSV_FILE,
            index=False,
            encoding="utf-8"
        )

    return len(records)