from datetime import date
from pathlib import Path

import pandas as pd


DATASET_PATH = Path("dataset/artDataset.csv")
OUTPUT_PATH = Path("age_bucket_artworks.txt")


def parse_price(value):
    if pd.isna(value):
        return pd.NA

    cleaned = (
        str(value)
        .replace("USD", "")
        .replace("$", "")
        .replace(",", "")
        .strip()
    )
    if not cleaned:
        return pd.NA

    try:
        return float(cleaned)
    except ValueError:
        return pd.NA


def parse_year(value):
    if pd.isna(value):
        return pd.NA

    extracted = pd.Series(str(value)).str.extract(r"(\d{4})", expand=False)
    if extracted.empty or pd.isna(extracted.iloc[0]):
        return pd.NA

    year = int(extracted.iloc[0])
    current_year = date.today().year
    if 1000 <= year <= current_year:
        return year
    return pd.NA


def clean_text(value, fallback="[unknown]"):
    if pd.isna(value):
        return fallback

    text = str(value).strip()
    if not text or text.lower() in {"nan", "[nan]", "none"}:
        return fallback
    return text


def money(value):
    return f"${value:,.2f}"


def age_bucket(age):
    if pd.isna(age):
        return pd.NA
    if age < 25:
        return "<25"
    if age <= 50:
        return "25-50"
    if age <= 75:
        return "50-75"
    if age <= 100:
        return "75-100"
    return ">100"


def format_records(records):
    lines = []
    for index, row in enumerate(records.itertuples(index=False), start=1):
        lines.extend(
            [
                f"{index}. {row.title}",
                f"   Artist: {row.artist}",
                f"   Year: {row.yearCreation}",
                f"   Artwork age: {int(row.artwork_age)} years",
                f"   Price: {money(row.price_numeric)}",
                f"   Movement: {row.movement}",
                f"   Period: {row.period}",
                "",
            ]
        )
    return lines


def build_report(df):
    buckets = ["<25", "25-50", "50-75", "75-100", ">100"]
    lines = [
        "Representative Artworks by Age Bucket",
        "=" * 44,
        f"Dataset: {DATASET_PATH}",
        f"Current year used for age: {date.today().year}",
        "",
    ]

    for bucket in buckets:
        bucket_df = df[df["age_bucket"] == bucket].copy()
        lines.extend(
            [
                "",
                "=" * 80,
                f"AGE BUCKET: {bucket}",
                "=" * 80,
                f"Artworks in bucket: {len(bucket_df)}",
                "",
            ]
        )

        if bucket_df.empty:
            lines.extend(["No artworks found for this bucket.", ""])
            continue

        top_5 = bucket_df.sort_values("price_numeric", ascending=False).head(5)
        bottom_5 = bucket_df.sort_values("price_numeric", ascending=True).head(5)

        lines.extend(["Top 5 artworks by price", "-" * 26, ""])
        lines.extend(format_records(top_5))
        lines.extend(["Bottom 5 artworks by price", "-" * 29, ""])
        lines.extend(format_records(bottom_5))

    return "\n".join(lines).rstrip() + "\n"


def main():
    try:
        df = pd.read_csv(DATASET_PATH)
    except FileNotFoundError:
        print(f"Could not find dataset at: {DATASET_PATH}")
        return
    except pd.errors.EmptyDataError:
        print(f"Dataset exists but is empty: {DATASET_PATH}")
        return

    unnamed_cols = [col for col in df.columns if str(col).startswith("Unnamed") or str(col) == ""]
    if unnamed_cols:
        df = df.drop(columns=unnamed_cols)

    required_cols = ["price", "artist", "title", "yearCreation", "period", "movement"]
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        print(f"Missing required columns: {missing}")
        return

    df["price_numeric"] = pd.to_numeric(df["price"].apply(parse_price), errors="coerce")
    df["year_numeric"] = pd.to_numeric(df["yearCreation"].apply(parse_year), errors="coerce")
    df["artwork_age"] = date.today().year - df["year_numeric"]
    df["age_bucket"] = df["artwork_age"].apply(age_bucket)

    for col in ["artist", "title", "yearCreation", "period", "movement"]:
        df[col] = df[col].apply(clean_text)

    clean = df.dropna(subset=["price_numeric", "artwork_age", "age_bucket"]).copy()
    report = build_report(clean)

    print(report)
    OUTPUT_PATH.write_text(report, encoding="utf-8")
    print(f"Saved report to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
