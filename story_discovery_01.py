from datetime import date

import pandas as pd


DATASET_PATH = "dataset/artDataset.csv"
TOP_N = 20


def print_section(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def print_angle(text):
    print(f"\nPossible narrative angle: {text}")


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

    text = str(value)
    matches = pd.Series(text).str.extract(r"(\d{4})", expand=False)
    if matches.empty or pd.isna(matches.iloc[0]):
        return pd.NA

    year = int(matches.iloc[0])
    current_year = date.today().year
    if 1000 <= year <= current_year:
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


def summarize_top_bottom(df):
    display_cols = ["price_numeric", "artist", "title", "yearCreation", "signed", "period", "movement"]

    print("\nTop 20 highest prices:")
    top_prices = df.sort_values("price_numeric", ascending=False).head(TOP_N)[display_cols].copy()
    top_prices["price_numeric"] = money_series(top_prices["price_numeric"])
    print(top_prices.to_string(index=False))

    print("\nBottom 20 prices:")
    bottom_prices = df.sort_values("price_numeric", ascending=True).head(TOP_N)[display_cols].copy()
    bottom_prices["price_numeric"] = money_series(bottom_prices["price_numeric"])
    print(bottom_prices.to_string(index=False))


def value_concentration(df):
    priced = df.dropna(subset=["price_numeric"]).sort_values("price_numeric", ascending=False)
    total_value = priced["price_numeric"].sum()

    rows = []
    for share in [0.01, 0.05, 0.10, 0.20]:
        row_count = max(1, int(len(priced) * share))
        segment_value = priced.head(row_count)["price_numeric"].sum()
        rows.append(
            {
                "top_group": f"Top {int(share * 100)}%",
                "artworks": row_count,
                "value": segment_value,
                "share_of_total_value": segment_value / total_value if total_value else 0,
            }
        )

    result = pd.DataFrame(rows)
    result["value"] = money_series(result["value"])
    result["share_of_total_value"] = result["share_of_total_value"].map(lambda value: f"{value:.2%}")
    print(result.to_string(index=False))


def print_group_analysis(df, group_col, title):
    print_section(title)
    grouped = (
        df.dropna(subset=["price_numeric"])
        .groupby(group_col, dropna=False)
        .agg(
            count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
            total_value=("price_numeric", "sum"),
        )
        .sort_values("total_value", ascending=False)
    )

    display = grouped.copy()
    for col in ["average_price", "median_price", "total_value"]:
        display[col] = money_series(display[col])
    print(display.to_string())


def main():
    print_section("Loading Dataset Safely")
    try:
        df = pd.read_csv(DATASET_PATH)
    except FileNotFoundError:
        print(f"Could not find dataset at: {DATASET_PATH}")
        return
    except pd.errors.EmptyDataError:
        print(f"Dataset exists but is empty: {DATASET_PATH}")
        return
    except Exception as exc:
        print(f"Could not load dataset: {exc}")
        return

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
        return

    df["price_numeric"] = df["price"].apply(parse_price)
    df["price_numeric"] = pd.to_numeric(df["price_numeric"], errors="coerce")

    print(f"Shape: {df.shape}")
    print("\nColumn types:")
    print(df.dtypes.to_string())
    print("\nMissing values:")
    print(df.isna().sum().to_string())
    print_angle(
        "The first question is whether the dataset itself has gaps or messy fields that can become part of the story."
    )

    priced = df.dropna(subset=["price_numeric"]).copy()

    print_section("Price Distribution")
    price_stats = priced["price_numeric"].agg(["min", "max", "mean", "median", "std", "skew"])
    print(f"Min:     ${price_stats['min']:,.2f}")
    print(f"Max:     ${price_stats['max']:,.2f}")
    print(f"Mean:    ${price_stats['mean']:,.2f}")
    print(f"Median:  ${price_stats['median']:,.2f}")
    print(f"Std:     ${price_stats['std']:,.2f}")
    print(f"Skew:    {price_stats['skew']:,.4f}")
    summarize_top_bottom(priced)
    mean_to_median = price_stats["mean"] / price_stats["median"] if price_stats["median"] else float("nan")
    print_angle(
        f"The mean price is {mean_to_median:.1f}x the median, which hints at a market pulled upward by a few extreme sales."
    )

    print_section("Outlier Detection")
    q1 = priced["price_numeric"].quantile(0.25)
    q3 = priced["price_numeric"].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    iqr_outliers = priced[
        (priced["price_numeric"] < lower_bound) | (priced["price_numeric"] > upper_bound)
    ].sort_values("price_numeric", ascending=False)

    z_std = priced["price_numeric"].std()
    priced["z_score"] = (
        (priced["price_numeric"] - priced["price_numeric"].mean()) / z_std if z_std else 0
    )
    z_outliers = priced[priced["z_score"].abs() > 3].sort_values("price_numeric", ascending=False)

    print(f"IQR lower bound: ${lower_bound:,.2f}")
    print(f"IQR upper bound: ${upper_bound:,.2f}")
    print(f"IQR outliers: {len(iqr_outliers)} artworks")
    print(f"Z-score outliers above |3|: {len(z_outliers)} artworks")
    print("\nLargest IQR outliers:")
    iqr_display = iqr_outliers.head(TOP_N)[["price_numeric", "artist", "title", "period", "movement"]].copy()
    iqr_display["price_numeric"] = money_series(iqr_display["price_numeric"])
    print(iqr_display.to_string(index=False))
    print_angle(
        "If the same artworks keep appearing as outliers, the story may be about how exceptional sales distort every normal-looking average."
    )

    print_section("Concentration of Value")
    value_concentration(priced)
    print_angle(
        "A strong top-heavy share could frame the art market as a winner-take-most economy rather than a broad marketplace."
    )

    print_section("Artist Analysis")
    artist_groups = (
        priced.groupby("artist", dropna=False)
        .agg(
            artwork_count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
            total_value=("price_numeric", "sum"),
        )
        .sort_values("total_value", ascending=False)
    )

    print("\nTop artists by average price, minimum 2 artworks:")
    avg_display = artist_groups[artist_groups["artwork_count"] >= 2].sort_values(
        "average_price", ascending=False
    ).head(20).copy()
    for col in ["average_price", "median_price", "total_value"]:
        avg_display[col] = money_series(avg_display[col])
    print(avg_display.to_string())

    print("\nTop artists by total value:")
    total_display = artist_groups.head(20).copy()
    for col in ["average_price", "median_price", "total_value"]:
        total_display[col] = money_series(total_display[col])
    print(total_display.to_string())

    print("\nNumber of artworks per artist:")
    print(artist_groups.sort_values("artwork_count", ascending=False).head(20)["artwork_count"].to_string())

    total_market_value = priced["price_numeric"].sum()
    top_10_artist_value = artist_groups.head(10)["total_value"].sum()
    top_10_artist_share = top_10_artist_value / total_market_value if total_market_value else 0
    top_10_artist_count_share = 10 / artist_groups.shape[0] if artist_groups.shape[0] else 0
    print(
        f"\nTop 10 artists are {top_10_artist_count_share:.2%} of artists "
        f"but hold {top_10_artist_share:.2%} of total value."
    )
    print_angle(
        "If a tiny artist elite controls a large share of value, the narrative can contrast artistic diversity with market concentration."
    )

    print_section("Signed Analysis")
    signed_text_counts = priced["signed"].fillna("[missing]").value_counts()
    print("Most common raw signed-field values:")
    print(signed_text_counts.head(15).to_string())

    binary_signed = (
        priced.assign(signed_status=priced["signed"].apply(classify_signed))
        .groupby("signed_status")
        .agg(
            count=("price_numeric", "size"),
            average_price=("price_numeric", "mean"),
            median_price=("price_numeric", "median"),
            total_value=("price_numeric", "sum"),
        )
    )

    print("\nSigned vs unsigned or unclear:")
    signed_display = binary_signed.copy()
    for col in ["average_price", "median_price", "total_value"]:
        signed_display[col] = money_series(signed_display[col])
    print(signed_display.to_string())

    if {"Signed", "Unsigned or unclear"}.issubset(binary_signed.index):
        signed_avg = binary_signed.loc["Signed", "average_price"]
        unsigned_avg = binary_signed.loc["Unsigned or unclear", "average_price"]
        signed_med = binary_signed.loc["Signed", "median_price"]
        unsigned_med = binary_signed.loc["Unsigned or unclear", "median_price"]
        avg_diff = ((signed_avg - unsigned_avg) / unsigned_avg * 100) if unsigned_avg else float("nan")
        med_diff = ((signed_med - unsigned_med) / unsigned_med * 100) if unsigned_med else float("nan")
        print(f"\nAverage price percentage difference: {avg_diff:,.2f}%")
        print(f"Median price percentage difference: {med_diff:,.2f}%")
    print_angle(
        "The signature field may reveal whether authenticity markers command a premium, or whether expensive works often rely on reputation alone."
    )

    print_group_analysis(priced, "movement", "Movement Analysis")
    print_angle(
        "Movements with modest counts but huge total value are good candidates for a story about taste, scarcity, and market mythology."
    )

    print_group_analysis(priced, "period", "Period Analysis")
    print_angle(
        "If newer periods beat older ones, the story may challenge the assumption that age automatically creates higher market value."
    )

    print_section("Age Analysis")
    current_year = date.today().year
    priced["year_numeric"] = priced["yearCreation"].apply(parse_year)
    priced["year_numeric"] = pd.to_numeric(priced["year_numeric"], errors="coerce")
    priced["artwork_age"] = current_year - priced["year_numeric"]
    age_price = priced.dropna(subset=["artwork_age", "price_numeric"])
    correlation = age_price["artwork_age"].corr(age_price["price_numeric"])
    print(f"Current year used: {current_year}")
    print(f"Artworks with parseable creation years: {len(age_price)} of {len(priced)}")
    print(f"Correlation between artwork age and price: {correlation:,.4f}")

    print("\nOldest 20 artworks:")
    oldest = age_price.sort_values("artwork_age", ascending=False).head(20)[
        ["artwork_age", "yearCreation", "price_numeric", "artist", "title", "period", "movement"]
    ].copy()
    oldest["artwork_age"] = oldest["artwork_age"].map(lambda value: f"{value:.0f} years")
    oldest["price_numeric"] = money_series(oldest["price_numeric"])
    print(oldest.to_string(index=False))
    print_angle(
        "A weak age-price relationship would be a strong counterintuitive angle: the market may reward narrative, name, and movement more than age."
    )

    print_section("Story Discovery Summary")
    print("Use the sections above to look for contradictions, not just rankings:")
    print("- Are the highest prices concentrated in a few artists, periods, or movements?")
    print("- Do signed works actually outperform unsigned or unclear works?")
    print("- Does age matter less than expected?")
    print("- Are there low-count movements or periods with surprisingly high value?")
    print("- Are the outliers so powerful that they rewrite the meaning of the average?")


if __name__ == "__main__":
    main()
