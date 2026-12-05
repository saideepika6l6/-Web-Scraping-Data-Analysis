
import pandas as pd
import os

# Read scraped CSV file
input_file = "data/scraped_data.csv"

df = pd.read_csv(input_file)

print("Original data:", len(df))

# Remove empty values
df = df.dropna(subset=["Paragraph"])

# Remove empty paragraphs
df["Paragraph"] = df["Paragraph"].astype(str).str.strip()
df = df[df["Paragraph"] != ""]

# Remove duplicate paragraphs
df = df.drop_duplicates(subset=["Paragraph"])

# Save preprocessed data
os.makedirs("data", exist_ok=True)

output_file = "data/preprocessed_data.csv"

df.to_csv(output_file, index=False, encoding="utf-8")

print("Preprocessing completed!")
print("Remaining records:", len(df))
print("Saved file:", output_file)
