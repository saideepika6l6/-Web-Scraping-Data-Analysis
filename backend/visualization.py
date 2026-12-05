
import pandas as pd
import matplotlib.pyplot as plt

# Read sentiment results
df = pd.read_csv("data/sentiment_results.csv")

# Count each sentiment
sentiment_counts = df["Sentiment"].value_counts()

# Bar Chart
plt.figure(figsize=(8, 5))
sentiment_counts.plot(kind="bar")

plt.title("Sentiment Analysis Results")
plt.xlabel("Sentiment")
plt.ylabel("Number of Paragraphs")
plt.xticks(rotation=0)

plt.tight_layout()
plt.savefig("data/sentiment_bar_chart.png")
plt.show()

# Pie Chart
plt.figure(figsize=(6, 6))
sentiment_counts.plot(
    kind="pie",
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Sentiment Distribution")
plt.ylabel("")

plt.tight_layout()
plt.savefig("data/sentiment_pie_chart.png")
plt.show()

print("Data Visualization Completed!")
