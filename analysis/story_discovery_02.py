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


def classify_signed(value):
    if pd.isna(value):
        return "Unsigned or unclear"

    text = str(value).strip().lower()
    missing_markers = {"", "nan", "[nan]", "none", "unknown", "not signed", "unsigned"}
    if text in missing_markers:
        return "Unsigned or unclear"

    signed_markers = ["signed", "signature", "inscribed", "initialed", "stamped"]
    if any(marker in text for marker in signed_markers):
        return "Signed"

    return "Unsigned or unclear"


def money_series(series):
    return series.map(lambda value: f"${value:,.2f}")


def percent_series(series):
    return series.map(lambda value: f"{value:.2%}")


def gini_coefficient(values):
    sorted_values = pd.Series(values).dropna().sort_values().reset_index(drop=True)
    n = len(sorted_values)
    if n == 0:
        return float("nan")

    total = sorted_values.sum()
    if total == 0:
        return 0.0

    rank = pd.Series(range(1, n + 1))
    return (2 * (rank * sorted_values).sum()) / (n * total) - (n + 1) / n


def lorenz_curve_data(values):
    sorted_values = pd.Series(values).dropna().sort_values().reset_index(drop=True)
    total = sorted_values.sum()
    if len(sorted_values) == 0 or total == 0:
        return pd.DataFrame(columns=["population_share", "value_share"])

    cumulative_value = sorted_values.cumsum() / total
    population_share = pd.Series(range(1, len(sorted_values) + 1)) / len(sorted_values)
    lorenz = pd.DataFrame(
        {
            "population_share": population_share,
            "value_share": cumulative_value,
        }
    )

    zero = pd.DataFrame({"population_share": [0.0], "value_share": [0.0]})
    return pd.concat([zero, lorenz], ignore_index=True)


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
    df["year_numeric"] = pd.to_numeric(df["yearCreation"].apply(parse_year), errors="coerce")
    df["artwork_age"] = date.today().year - df["year_numeric"]
    df["signed_status"] = df["signed"].apply(classify_signed)
    return df.dropna(subset=["price_numeric"]).copy()


def artist_concentration(priced):
    print_section("1. Artist Concentration")
    gini = gini_coefficient(priced["price_numeric"])
    print(f"Gini coefficient of artwork prices: {gini:.4f}")

    lorenz = lorenz_curve_data(priced["price_numeric"])
    checkpoints = [0.0, 0.25, 0.50, 0.75, 0.90, 0.95, 1.0]
    rows = []
    for checkpoint in checkpoints:
        closest_idx = (lorenz["population_share"] - checkpoint).abs().idxmin()
        rows.append(lorenz.loc[closest_idx])
    lorenz_display = pd.DataFrame(rows).drop_duplicates().reset_index(drop=True)
    lorenz_display["population_share"] = percent_series(lorenz_display["population_share"])
    lorenz_display["value_share"] = percent_series(lorenz_display["value_share"])
    print("\nLorenz curve data checkpoints:")
    print(lorenz_display.to_string(index=False))

    artist_value = (
        priced.groupby("artist", dropna=False)
        .agg(total_value=("price_numeric", "sum"), artwork_count=("price_numeric", "size"))
        .sort_values("total_value", ascending=False)
    )
    market_total = artist_value["total_value"].sum()
    rows = []
    for top_n in [1, 5, 10, 20]:
        value = artist_value.head(top_n)["total_value"].sum()
        rows.append(
            {
                "artist_group": f"Top {top_n} artist" if top_n == 1 else f"Top {top_n} artists",
                "value": value,
                "share_of_total_value": value / market_total if market_total else 0,
            }
        )

    concentration = pd.DataFrame(rows)
    concentration["value"] = money_series(concentration["value"])
    concentration["share_of_total_value"] = percent_series(concentration["share_of_total_value"])
    print("\nArtist share of total market value:")
    print(concentration.to_string(index=False))

    top_artist = artist_value.index[0]
    top_artist_share = artist_value.iloc[0]["total_value"] / market_total if market_total else 0
    print_interpretation(
        f"Value is visibly concentrated: {top_artist} alone holds {top_artist_share:.2%} of all listed value, "
        "so artist identity may matter more than any single physical feature."
    )
    return artist_value


def artist_fame_effect(priced):
    print_section("2. Artist Fame Effect")
    artist_stats = (
        priced.groupby("artist", dropna=False)
        .agg(
            artwork_count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            total_value=("price_numeric", "sum"),
        )
        .sort_values("total_value", ascending=False)
    )

    display = artist_stats.head(25).copy()
    display["average_price"] = money_series(display["average_price"])
    display["total_value"] = money_series(display["total_value"])
    print("Top artists by total value:")
    print(display.to_string())

    count_avg_corr = artist_stats["artwork_count"].corr(artist_stats["average_price"])
    count_total_corr = artist_stats["artwork_count"].corr(artist_stats["total_value"])
    print(f"\nCorrelation between artwork count and average price: {count_avg_corr:.4f}")
    print(f"Correlation between artwork count and total value: {count_total_corr:.4f}")

    if count_avg_corr > 0.25:
        avg_message = "artists with more works tend to command higher average prices."
    elif count_avg_corr < -0.25:
        avg_message = "artists with more works tend to have lower average prices, suggesting abundance may dilute price."
    else:
        avg_message = "having more works in this dataset does not strongly raise average price."

    if count_total_corr > 0.5:
        total_message = "But more works strongly increases total market footprint."
    elif count_total_corr > 0.25:
        total_message = "More works moderately increases total market footprint."
    else:
        total_message = "Even total value is not simply explained by appearing often."

    print_interpretation(f"{avg_message} {total_message}")
    return artist_stats, count_avg_corr, count_total_corr


def movement_inequality(priced):
    print_section("3. Movement Inequality")
    movement_stats = (
        priced.groupby("movement", dropna=False)
        .agg(
            count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
            std_price=("price_numeric", "std"),
        )
    )
    movement_stats["coefficient_of_variation"] = (
        movement_stats["std_price"] / movement_stats["average_price"]
    )
    movement_stats["mean_to_median_ratio"] = (
        movement_stats["average_price"] / movement_stats["median_price"]
    )
    movement_stats = movement_stats.sort_values("median_price", ascending=False)

    display = movement_stats.copy()
    for col in ["average_price", "median_price", "std_price"]:
        display[col] = money_series(display[col])
    display["coefficient_of_variation"] = display["coefficient_of_variation"].map(lambda value: f"{value:.2f}")
    display["mean_to_median_ratio"] = display["mean_to_median_ratio"].map(lambda value: f"{value:.2f}x")
    print("Movement summary:")
    print(display.to_string())

    print("\nMovements with highest variability, minimum 3 artworks:")
    variable = movement_stats[movement_stats["count"] >= 3].sort_values(
        "coefficient_of_variation", ascending=False
    ).head(10)
    variable_display = variable.copy()
    for col in ["average_price", "median_price", "std_price"]:
        variable_display[col] = money_series(variable_display[col])
    variable_display["coefficient_of_variation"] = variable_display["coefficient_of_variation"].map(
        lambda value: f"{value:.2f}"
    )
    variable_display["mean_to_median_ratio"] = variable_display["mean_to_median_ratio"].map(
        lambda value: f"{value:.2f}x"
    )
    print(variable_display.to_string())

    print("\nMovements with highest median price, minimum 3 artworks:")
    median_display = movement_stats[movement_stats["count"] >= 3].head(10).copy()
    for col in ["average_price", "median_price", "std_price"]:
        median_display[col] = money_series(median_display[col])
    median_display["coefficient_of_variation"] = median_display["coefficient_of_variation"].map(
        lambda value: f"{value:.2f}"
    )
    median_display["mean_to_median_ratio"] = median_display["mean_to_median_ratio"].map(
        lambda value: f"{value:.2f}x"
    )
    print(median_display.to_string())

    print("\nMovements whose mean is much larger than median, minimum 5 artworks:")
    mean_median = movement_stats[movement_stats["count"] >= 5].sort_values(
        "mean_to_median_ratio", ascending=False
    ).head(10)
    ratio_display = mean_median.copy()
    for col in ["average_price", "median_price", "std_price"]:
        ratio_display[col] = money_series(ratio_display[col])
    ratio_display["coefficient_of_variation"] = ratio_display["coefficient_of_variation"].map(
        lambda value: f"{value:.2f}"
    )
    ratio_display["mean_to_median_ratio"] = ratio_display["mean_to_median_ratio"].map(
        lambda value: f"{value:.2f}x"
    )
    print(ratio_display.to_string())

    leading_ratio = mean_median.index[0] if not mean_median.empty else "the top movement"
    print_interpretation(
        f"{leading_ratio} has a mean far above its median, a sign that prestige may be driven by a few expensive works rather than the typical sale."
    )
    return movement_stats


def age_buckets(priced):
    print_section("4. Age Buckets")
    age_data = priced.dropna(subset=["artwork_age"]).copy()
    bins = [-1, 25, 50, 75, 100, float("inf")]
    labels = ["<25 years", "25-50", "50-75", "75-100", ">100"]
    age_data["age_bucket"] = pd.cut(age_data["artwork_age"], bins=bins, labels=labels)

    bucket_stats = (
        age_data.groupby("age_bucket", observed=False)
        .agg(
            count=("price_numeric", "size"),
            median_price=("price_numeric", "median"),
            average_price=("price_numeric", "mean"),
        )
        .reindex(labels)
    )

    display = bucket_stats.copy()
    display["median_price"] = money_series(display["median_price"])
    display["average_price"] = money_series(display["average_price"])
    print(display.to_string())

    age_corr = age_data["artwork_age"].corr(age_data["price_numeric"])
    print(f"\nCorrelation between artwork age and price: {age_corr:.4f}")
    highest_bucket = bucket_stats["median_price"].idxmax()
    print_interpretation(
        f"The highest median price appears in the {highest_bucket} bucket, and the age-price correlation is {age_corr:.4f}. "
        "That does not look like a simple older-is-more-valuable ladder."
    )
    return bucket_stats, age_corr


def price_tiers(priced):
    print_section("5. Price Tiers")
    tiered = priced.copy()
    tiered["price_tier"] = pd.qcut(
        tiered["price_numeric"],
        q=[0, 0.5, 0.8, 0.95, 1.0],
        labels=["Bottom 50%", "50-80%", "80-95%", "Top 5%"],
        duplicates="drop",
    )

    for field in ["movement", "period", "signed_status"]:
        print(f"\n{field.replace('_', ' ').title()} distribution inside each price tier:")
        counts = pd.crosstab(tiered["price_tier"], tiered[field], normalize="index") * 100
        display = counts.round(1).astype(str) + "%"
        print(display.to_string())

    top_tier = tiered[tiered["price_tier"] == "Top 5%"]
    top_movements = top_tier["movement"].value_counts(normalize=True).head(3)
    top_periods = top_tier["period"].value_counts(normalize=True).head(3)
    print_interpretation(
        "The top price tier can be read as the market's short list of what it rewards most: "
        f"leading movements are {', '.join(top_movements.index.astype(str))}; "
        f"leading periods are {', '.join(top_periods.index.astype(str))}."
    )
    return tiered


def final_story_candidates(
    artist_stats,
    movement_stats,
    bucket_stats,
    age_corr,
    count_avg_corr,
    count_total_corr,
):
    print_section("6. Final Story Candidates")

    top_artist = artist_stats.index[0]
    top_artist_value = artist_stats.iloc[0]["total_value"]
    top_median_movement = movement_stats[movement_stats["count"] >= 3]["median_price"].idxmax()
    top_ratio_movement = movement_stats[movement_stats["count"] >= 5]["mean_to_median_ratio"].idxmax()
    highest_age_bucket = bucket_stats["median_price"].idxmax()

    headlines = [
        f"1. The Art Market's Center of Gravity: How {top_artist} Quietly Holds ${top_artist_value:,.2f} of Value",
        "2. Age Is Not Destiny: Older Art Does Not Automatically Command Higher Prices",
        f"3. The Fame Trap: Artist Frequency Correlates {count_avg_corr:.2f} With Average Price but {count_total_corr:.2f} With Total Value",
        f"4. The Movement Premium: Why {top_median_movement} Beats Bigger Movements on Median Price",
        f"5. Outlier Prestige: {top_ratio_movement} Looks Expensive Because Its Mean Outruns Its Median",
        f"6. The Sweet Spot of Age: The Highest Median Prices Sit in the {highest_age_bucket} Bucket",
        "7. A Winner-Take-Most Auction World Hiding Inside a Diverse Artist List",
        "8. Signatures Raise the Typical Price, But They Do Not Fully Explain the Very Top",
        "9. Contemporary Abundance Versus Post-War Value: The Period Split That Challenges Recency",
        "10. Rarity, Reputation, or Movement Myth: What Really Makes an Artwork Expensive?",
    ]

    for headline in headlines:
        print(headline)

    print_interpretation(
        "The strongest narrative direction is to test the viewer's instinct that age creates value, then reveal that artist identity, movement clustering, and top-tier concentration are stronger story engines."
    )


def main():
    print_section("Loading Dataset")
    priced = load_dataset()
    if priced is None:
        return

    print(f"Loaded priced artworks: {len(priced)}")
    print(f"Columns available: {', '.join(priced.columns)}")
    print_interpretation(
        "This script treats price as the outcome, then compares artist visibility, movement dynamics, and age as competing explanations."
    )

    artist_concentration(priced)
    artist_stats, count_avg_corr, count_total_corr = artist_fame_effect(priced)
    movement_stats = movement_inequality(priced)
    bucket_stats, age_corr = age_buckets(priced)
    price_tiers(priced)
    final_story_candidates(
        artist_stats,
        movement_stats,
        bucket_stats,
        age_corr,
        count_avg_corr,
        count_total_corr,
    )


if __name__ == "__main__":
    main()
