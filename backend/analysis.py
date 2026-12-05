import pandas as pd
from textblob import TextBlob
import os
import matplotlib.pyplot as plt


# STEP 1: Sentiment Analysis
def analyze_sentiment(text):

    analysis = TextBlob(str(text))
    score = analysis.sentiment.polarity

    if score > 0:
        return "Positive"

    elif score < 0:
        return "Negative"

    else:
        return "Neutral"


# STEP 2: Analyze News
def analyze_news():

    file_path = "data/news_data.csv"

    if not os.path.exists(file_path):
        print("News data file not found!")
        return

    df = pd.read_csv(file_path)

    # Combine title and description
    df["text"] = df["title"].fillna("") + " " + df["description"].fillna("")

    # Perform sentiment analysis
    df["sentiment"] = df["text"].apply(analyze_sentiment)

    # Display results
    print("\nSentiment Analysis Results:\n")
    print(df[["title", "sentiment"]].to_string(index=False))

    # Sentiment count
    print("\nSentiment Summary:")
    print(df["sentiment"].value_counts())

    # Save results
    df.to_csv("data/news_sentiment.csv", index=False)

    print("\nSentiment results saved successfully!")


# STEP 3: Create Graphs
def create_sentiment_graph():

    df = pd.read_csv("data/news_sentiment.csv")

    sentiment_counts = df["sentiment"].value_counts()

    print("\nSentiment Counts:")
    print(sentiment_counts)

    # BAR CHART
    plt.figure(figsize=(8, 5))

    sentiment_counts.plot(kind="bar")

    plt.title("News Sentiment Analysis")
    plt.xlabel("Sentiment")
    plt.ylabel("Number of Articles")
    plt.xticks(rotation=0)

    plt.tight_layout()

    plt.savefig("data/sentiment_bar_chart.png")

    plt.show()

    print("\nBar chart saved successfully!")

    # PIE CHART
    plt.figure(figsize=(7, 7))

    sentiment_counts.plot(
        kind="pie",
        autopct="%1.1f%%"
    )

    plt.title("News Sentiment Percentage")
    plt.ylabel("")

    plt.tight_layout()

    plt.savefig("data/sentiment_pie_chart.png")

    plt.show()

    print("\nPie chart saved successfully!")


# STEP 4: Run the program
if __name__ == "__main__":

    analyze_news()

    create_sentiment_graph()