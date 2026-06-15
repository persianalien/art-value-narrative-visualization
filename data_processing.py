from datetime import date
import json
from pathlib import Path

import pandas as pd


DATASET_PATH = Path("dataset/artDataset.csv")
DATA_DIR = Path("data")
ART_CLEAN_PATH = DATA_DIR / "art_clean.json"
SUMMARY_PATH = DATA_DIR / "summary.json"
STORY_DATA_JS_PATH = DATA_DIR / "art_story_data.js"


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


def signed_flag(value):
    return "Signed" if clean_text(value, fallback="") else "Unsigned"


def money(value):
    return f"${value:,.2f}"


def percent(value):
    return round(value * 100, 2)


def value_counts_payload(series, limit=None):
    counts = series.value_counts()
    if limit:
        counts = counts.head(limit)
    total = counts.sum()
    return [
        {
            "label": str(label),
            "count": int(count),
            "share": percent(count / total) if total else 0,
        }
        for label, count in counts.items()
    ]


def record_payload(row):
    return {
        "artist": row["artist"],
        "title": row["title"],
        "price_numeric": float(row["price_numeric"]),
        "price_label": money(row["price_numeric"]),
        "yearCreation": row["yearCreation"],
        "year_numeric": None if pd.isna(row["year_numeric"]) else int(row["year_numeric"]),
        "artwork_age": None if pd.isna(row["artwork_age"]) else int(row["artwork_age"]),
        "signed_flag": row["signed_flag"],
        "period": row["period"],
        "movement": row["movement"],
    }


def build_clean_data():
    df = pd.read_csv(DATASET_PATH)
    unnamed_cols = [col for col in df.columns if str(col).startswith("Unnamed") or str(col) == ""]
    if unnamed_cols:
        df = df.drop(columns=unnamed_cols)

    df["price_numeric"] = pd.to_numeric(df["price"].apply(parse_price), errors="coerce")
    df["artist"] = df["artist"].apply(lambda value: clean_text(value, "[unknown artist]"))
    df["title"] = df["title"].apply(lambda value: clean_text(value, "[untitled]"))
    df["period"] = df["period"].apply(lambda value: clean_text(value, "[unknown period]"))
    df["movement"] = df["movement"].apply(lambda value: clean_text(value, "[unknown movement]"))
    df["yearCreation"] = df["yearCreation"].apply(lambda value: clean_text(value, "[unknown year]"))
    df["year_numeric"] = pd.to_numeric(df["yearCreation"].apply(parse_year), errors="coerce")
    df["artwork_age"] = date.today().year - df["year_numeric"]
    df["signed_flag"] = df["signed"].apply(signed_flag)

    clean_cols = [
        "price_numeric",
        "artist",
        "title",
        "yearCreation",
        "year_numeric",
        "artwork_age",
        "signed_flag",
        "period",
        "movement",
    ]
    return df.dropna(subset=["price_numeric"])[clean_cols].copy()


def build_summary(clean):
    priced_sorted = clean.sort_values("price_numeric", ascending=False)
    top_5_count = max(1, int(len(priced_sorted) * 0.05))
    top_5 = priced_sorted.head(top_5_count)
    top_5_cutoff = top_5["price_numeric"].min()
    total_value = clean["price_numeric"].sum()
    concentration = []
    for share in [0.01, 0.05, 0.10, 0.20]:
        count = max(1, int(len(priced_sorted) * share))
        value = priced_sorted.head(count)["price_numeric"].sum()
        concentration.append(
            {
                "group": f"Top {int(share * 100)}%",
                "artworks": int(count),
                "value": round(float(value), 2),
                "value_label": money(value),
                "share": percent(value / total_value) if total_value else 0,
            }
        )

    age_data = clean.dropna(subset=["artwork_age"]).copy()
    bins = [-1, 25, 50, 75, 100, float("inf")]
    labels = ["<25 years", "25-50", "50-75", "75-100", ">100"]
    age_data["age_bucket"] = pd.cut(age_data["artwork_age"], bins=bins, labels=labels)
    age_buckets = (
        age_data.groupby("age_bucket", observed=False)
        .agg(
            count=("price_numeric", "size"),
            median_price=("price_numeric", "median"),
            average_price=("price_numeric", "mean"),
        )
        .reindex(labels)
        .reset_index()
    )
    age_bucket_payload = []
    for _, row in age_buckets.iterrows():
        age_bucket_payload.append(
            {
                "bucket": str(row["age_bucket"]),
                "count": int(row["count"]),
                "median_price": round(float(row["median_price"]), 2),
                "median_label": money(row["median_price"]),
                "average_price": round(float(row["average_price"]), 2),
            }
        )

    old_low = (
        clean.dropna(subset=["artwork_age"])
        .query("artwork_age >= 75")
        .sort_values(["price_numeric", "artwork_age"], ascending=[True, False])
        .head(5)
    )
    new_high = (
        clean.dropna(subset=["artwork_age"])
        .query("artwork_age < 25")
        .sort_values("price_numeric", ascending=False)
        .head(5)
    )

    mean_price = clean["price_numeric"].mean()
    median_price = clean["price_numeric"].median()
    age_corr = clean.dropna(subset=["artwork_age"])["artwork_age"].corr(clean.dropna(subset=["artwork_age"])["price_numeric"])

    scatter = (
        clean.dropna(subset=["artwork_age"])
        .sort_values("price_numeric", ascending=False)
        .head(650)
        .apply(record_payload, axis=1)
        .tolist()
    )

    return {
        "generated_on": date.today().isoformat(),
        "record_count": int(len(clean)),
        "mean_price": round(float(mean_price), 2),
        "mean_label": money(mean_price),
        "median_price": round(float(median_price), 2),
        "median_label": money(median_price),
        "age_price_correlation": round(float(age_corr), 4),
        "age_buckets": age_bucket_payload,
        "top_5_cutoff": round(float(top_5_cutoff), 2),
        "top_5_cutoff_label": money(top_5_cutoff),
        "top_5_period_distribution": value_counts_payload(top_5["period"]),
        "top_5_movement_distribution": value_counts_payload(top_5["movement"]),
        "price_concentration": concentration,
        "comparison_examples": {
            "old_low": old_low.apply(record_payload, axis=1).tolist(),
            "new_high": new_high.apply(record_payload, axis=1).tolist(),
        },
        "top_5_artworks": top_5.apply(record_payload, axis=1).tolist(),
        "scatter": scatter,
    }


def main():
    DATA_DIR.mkdir(exist_ok=True)
    clean = build_clean_data()
    summary = build_summary(clean)

    clean.to_json(ART_CLEAN_PATH, orient="records", indent=2)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    STORY_DATA_JS_PATH.write_text(
        "window.ART_STORY_DATA = "
        + json.dumps({"summary": summary, "artworks": json.loads(clean.to_json(orient="records"))}, indent=2)
        + ";\n",
        encoding="utf-8",
    )

    print(f"Wrote {ART_CLEAN_PATH}")
    print(f"Wrote {SUMMARY_PATH}")
    print(f"Wrote {STORY_DATA_JS_PATH}")


if __name__ == "__main__":
    main()
