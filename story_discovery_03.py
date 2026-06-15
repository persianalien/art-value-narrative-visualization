from datetime import date

import pandas as pd


DATASET_PATH = "dataset/artDataset.csv"


def print_section(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def print_interpretation(text):
    print(f"\nInterpretation: {text}")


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
    if 1000 <= year <= date.today().year:
        return year
    return pd.NA


def clean_text(value, fallback="[missing]"):
    if pd.isna(value):
        return fallback

    text = str(value).strip()
    if not text or text.lower() in {"nan", "[nan]", "none"}:
        return fallback
    return text


def signed_from_non_empty_text(value):
    return "Signed" if clean_text(value, fallback="") else "Unsigned"


def money_series(series):
    return series.map(lambda value: f"${value:,.2f}")


def percent(value):
    return f"{value:.2%}"


def eta_squared(df, category_col, value_col):
    valid = df[[category_col, value_col]].dropna()
    if valid.empty:
        return 0.0

    overall_mean = valid[value_col].mean()
    total_ss = ((valid[value_col] - overall_mean) ** 2).sum()
    if total_ss == 0:
        return 0.0

    between_ss = 0.0
    for _, group in valid.groupby(category_col):
        between_ss += len(group) * ((group[value_col].mean() - overall_mean) ** 2)

    return between_ss / total_ss


def load_dataset():
    try:
        df = pd.read_csv(DATASET_PATH)
    except FileNotFoundError:
        print(f"Could not find dataset at: {DATASET_PATH}")
        return None
    except pd.errors.EmptyDataError:
        print(f"Dataset exists but is empty: {DATASET_PATH}")
        return None
    except Exception as exc:
        print(f"Could not load dataset: {exc}")
        return None

    unnamed_cols = [col for col in df.columns if str(col).startswith("Unnamed") or str(col) == ""]
    if unnamed_cols:
        df = df.drop(columns=unnamed_cols)

    required_cols = [
        "price",
        "artist",
        "title",
        "yearCreation",
        "signed",
        "condition",
        "period",
        "movement",
    ]
    missing_required = [col for col in required_cols if col not in df.columns]
    if missing_required:
        print(f"Missing required columns: {missing_required}")
        return None

    df["price_numeric"] = pd.to_numeric(df["price"].apply(parse_price), errors="coerce")
    df["artist_clean"] = df["artist"].apply(lambda value: clean_text(value, "[unknown artist]"))
    df["condition_clean"] = df["condition"].apply(lambda value: clean_text(value, "[missing condition]"))
    df["movement_clean"] = df["movement"].apply(lambda value: clean_text(value, "[missing movement]"))
    df["period_clean"] = df["period"].apply(lambda value: clean_text(value, "[missing period]"))
    df["signed_flag"] = df["signed"].apply(signed_from_non_empty_text)
    df["year_numeric"] = pd.to_numeric(df["yearCreation"].apply(parse_year), errors="coerce")
    df["artwork_age"] = date.today().year - df["year_numeric"]

    return df.dropna(subset=["price_numeric"]).copy()


def signed_analysis(priced):
    print_section("1. Signed Flag Analysis")
    tier_cutoff = priced["price_numeric"].quantile(0.95)
    signed_summary = (
        priced.assign(is_top_tier=priced["price_numeric"] >= tier_cutoff)
        .groupby("signed_flag")
        .agg(
            count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
            top_tier_count=("is_top_tier", "sum"),
            top_tier_rate=("is_top_tier", "mean"),
        )
    )

    display = signed_summary.copy()
    display["average_price"] = money_series(display["average_price"])
    display["median_price"] = money_series(display["median_price"])
    display["top_tier_rate"] = display["top_tier_rate"].map(percent)
    print(display.to_string())

    signed_median = signed_summary.loc["Signed", "median_price"] if "Signed" in signed_summary.index else 0
    unsigned_median = signed_summary.loc["Unsigned", "median_price"] if "Unsigned" in signed_summary.index else 0
    if unsigned_median:
        median_lift = (signed_median - unsigned_median) / unsigned_median
        lift_text = f"Signed works have a {median_lift:.2%} median-price lift over unsigned works."
    else:
        lift_text = "Unsigned median price is zero or missing, so median lift cannot be calculated."

    print_interpretation(
        f"{lift_text} This suggests signature helps explain the typical work, but top-tier rate shows whether it explains the elite tail."
    )
    return signed_summary


def condition_analysis(priced):
    print_section("2. Condition Analysis")
    condition_stats = (
        priced.groupby("condition_clean")
        .agg(
            count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
            total_value=("price_numeric", "sum"),
        )
        .sort_values(["median_price", "average_price"], ascending=False)
    )

    display = condition_stats.copy()
    for col in ["average_price", "median_price", "total_value"]:
        display[col] = money_series(display[col])
    print(display.head(30).to_string())

    repeated_conditions = condition_stats[condition_stats["count"] >= 3]
    if repeated_conditions.empty:
        print_interpretation(
            "Condition text is too fragmented to explain value reliably; most condition descriptions are unique."
        )
    else:
        best_condition = repeated_conditions["median_price"].idxmax()
        print_interpretation(
            f"Among repeated condition descriptions, '{best_condition}' has the highest median price. "
            "If condition labels are mostly long prose, they may be less explanatory than artist or movement."
        )
    return condition_stats


def artist_repeatability(priced):
    print_section("3. Artist Repeatability")
    artist_stats = (
        priced.groupby("artist_clean")
        .agg(
            count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
            std_price=("price_numeric", "std"),
            min_price=("price_numeric", "min"),
            max_price=("price_numeric", "max"),
        )
    )
    repeat_artists = artist_stats[artist_stats["count"] >= 3].copy()
    repeat_artists["coefficient_of_variation"] = repeat_artists["std_price"] / repeat_artists["average_price"]
    repeat_artists["price_range"] = repeat_artists["max_price"] - repeat_artists["min_price"]

    print("Artists with consistently high prices, minimum 3 artworks:")
    consistent = repeat_artists.sort_values(["median_price", "coefficient_of_variation"], ascending=[False, True]).head(15)
    consistent_display = consistent.copy()
    for col in ["average_price", "median_price", "std_price", "min_price", "max_price", "price_range"]:
        consistent_display[col] = money_series(consistent_display[col])
    consistent_display["coefficient_of_variation"] = consistent_display["coefficient_of_variation"].map(lambda value: f"{value:.2f}")
    print(consistent_display.to_string())

    print("\nArtists whose prices vary wildly, minimum 3 artworks:")
    wild = repeat_artists.sort_values(["coefficient_of_variation", "price_range"], ascending=False).head(15)
    wild_display = wild.copy()
    for col in ["average_price", "median_price", "std_price", "min_price", "max_price", "price_range"]:
        wild_display[col] = money_series(wild_display[col])
    wild_display["coefficient_of_variation"] = wild_display["coefficient_of_variation"].map(lambda value: f"{value:.2f}")
    print(wild_display.to_string())

    consistent_name = consistent.index[0] if not consistent.empty else "no repeated artist"
    wild_name = wild.index[0] if not wild.empty else "no repeated artist"
    print_interpretation(
        f"{consistent_name} looks like a repeatable high-value artist, while {wild_name} shows the widest price instability. "
        "Artist can explain value, but not always in the same way: some names are steady premiums, others are volatile brands."
    )
    return artist_stats, repeat_artists


def movement_period_interaction(priced):
    print_section("4. Movement + Period Interaction")
    combo_stats = (
        priced.groupby(["movement_clean", "period_clean"])
        .agg(
            count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
        )
        .sort_values(["median_price", "average_price"], ascending=False)
    )

    display = combo_stats.copy()
    display["average_price"] = money_series(display["average_price"])
    display["median_price"] = money_series(display["median_price"])
    print("Highest price-producing movement x period combinations:")
    print(display.head(30).to_string())

    repeated = combo_stats[combo_stats["count"] >= 3]
    if repeated.empty:
        print_interpretation(
            "Most movement-period combinations are too small, so single artworks can dominate the ranking."
        )
    else:
        best_combo = repeated.index[0]
        print_interpretation(
            f"Among combinations with at least 3 artworks, {best_combo[0]} + {best_combo[1]} has the strongest median price. "
            "This interaction may explain value better than age alone."
        )
    return combo_stats


def print_artwork_list(df, title):
    print(title)
    display = df[["artist_clean", "title", "price_numeric", "movement_clean", "period_clean", "yearCreation"]].copy()
    display = display.rename(
        columns={
            "artist_clean": "artist",
            "price_numeric": "price",
            "movement_clean": "movement",
            "period_clean": "period",
        }
    )
    display["price"] = money_series(display["price"])
    print(display.to_string(index=False))


def top_bottom_investigation(priced):
    print_section("5. Top 5% Investigation")
    top_cutoff = priced["price_numeric"].quantile(0.95)
    top_5 = priced[priced["price_numeric"] >= top_cutoff].sort_values("price_numeric", ascending=False)
    print(f"Top 5% cutoff: ${top_cutoff:,.2f}")
    print_artwork_list(top_5, "Top 5% most expensive artworks:")

    top_patterns = {
        "movement": top_5["movement_clean"].value_counts().head(5),
        "period": top_5["period_clean"].value_counts().head(5),
        "signed": top_5["signed_flag"].value_counts().head(5),
    }
    print("\nCommon top-tier patterns:")
    for label, counts in top_patterns.items():
        print(f"{label.title()}:")
        print(counts.to_string())

    print_interpretation(
        "The top 5% list is the best place to look for the dataset's value formula: repeated movements, periods, and artists matter more than broad averages."
    )

    print_section("6. Bottom 50% Investigation")
    bottom_cutoff = priced["price_numeric"].quantile(0.50)
    bottom_50 = priced[priced["price_numeric"] <= bottom_cutoff].sort_values("price_numeric", ascending=True)
    print(f"Bottom 50% cutoff: ${bottom_cutoff:,.2f}")
    print_artwork_list(bottom_50, "Bottom 50% artworks:")

    bottom_patterns = {
        "movement": bottom_50["movement_clean"].value_counts().head(5),
        "period": bottom_50["period_clean"].value_counts().head(5),
        "signed": bottom_50["signed_flag"].value_counts().head(5),
    }
    print("\nCommon bottom-tier patterns:")
    for label, counts in bottom_patterns.items():
        print(f"{label.title()}:")
        print(counts.to_string())

    print_interpretation(
        "Compare this list against the top 5%: the story is not just what expensive works have, but what low-priced works also have without becoming expensive."
    )
    return top_5, bottom_50


def explainability_ranking(priced):
    print_section("7. Explainability Ranking")
    scored = priced.copy()
    scored["age_filled"] = scored["artwork_age"]

    age_corr = scored[["age_filled", "price_numeric"]].dropna()["age_filled"].corr(
        scored[["age_filled", "price_numeric"]].dropna()["price_numeric"]
    )
    signature_eta = eta_squared(scored, "signed_flag", "price_numeric")
    movement_eta = eta_squared(scored, "movement_clean", "price_numeric")
    period_eta = eta_squared(scored, "period_clean", "price_numeric")
    artist_eta = eta_squared(scored, "artist_clean", "price_numeric")

    ranking = pd.DataFrame(
        [
            {"factor": "age", "association_score": abs(age_corr), "method": "absolute correlation"},
            {"factor": "signature", "association_score": signature_eta, "method": "eta squared"},
            {"factor": "movement", "association_score": movement_eta, "method": "eta squared"},
            {"factor": "period", "association_score": period_eta, "method": "eta squared"},
            {"factor": "artist", "association_score": artist_eta, "method": "eta squared"},
        ]
    ).sort_values("association_score", ascending=False)

    print(ranking.to_string(index=False, formatters={"association_score": "{:.4f}".format}))

    strongest = ranking.iloc[0]["factor"]
    weakest = ranking.iloc[-1]["factor"]
    print_interpretation(
        f"The strongest apparent association is {strongest}; the weakest is {weakest}. "
        "These scores are simple exploratory signals, not prediction-model evidence."
    )
    return ranking


def main():
    print_section("Loading Dataset")
    priced = load_dataset()
    if priced is None:
        return

    print(f"Loaded priced artworks: {len(priced)}")
    print(f"Current year used for age: {date.today().year}")
    print_interpretation(
        "The working question is: if age is weak, do signature, condition, artist, movement, or period explain value better?"
    )

    signed_analysis(priced)
    condition_analysis(priced)
    artist_repeatability(priced)
    movement_period_interaction(priced)
    top_bottom_investigation(priced)
    ranking = explainability_ranking(priced)

    print_section("Final Conclusion")
    ordered = " > ".join(ranking["factor"].tolist())
    print(f"Exploratory ranking: {ordered}")
    print(
        "Final conclusion: age alone does not appear to explain value well in this dataset. "
        "The stronger story is that price is shaped by artist identity and movement-period context, "
        "while signature and condition add nuance but do not fully explain the expensive tail."
    )


if __name__ == "__main__":
    main()
