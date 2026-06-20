import pandas as pd

df = pd.read_csv("dataset/artDataset.csv")

print(df.shape)
print()

print("Unique artists:", df["artist"].nunique())
print("Unique movements:", df["movement"].nunique())
print("Unique periods:", df["period"].nunique())
print()

print(df["movement"].value_counts().head(20))
print()

print(df["period"].value_counts().head(20))