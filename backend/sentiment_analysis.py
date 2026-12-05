import pandas as pd
from textblob import TextBlob

# Read preprocessed data
input_file = "data/preprocessed_data.csv"
df = pd.read_csv(input_file)

# Function to find sentiment
def analyze_sentiment(text):
    analysis = TextBlob(str(text))
    polarity = analysis.sentiment.polarity

    if polarity > 0:
        return "Positive"
    elif polarity < 0:
        return "Negative"
    else:
        return "Neutral"

# Apply sentiment analysis
df["Sentiment"] = df["Paragraph"].apply(analyze_sentiment)

# Save result
output_file = "data/sentiment_results.csv"
df.to_csv(output_file, index=False, encoding="utf-8")

# Display results
print("Sentiment Analysis Completed!")
print(df["Sentiment"].value_counts())
print("Saved file:", output_file)
