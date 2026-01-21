import pandas as pd
import yaml
import numpy as np

def load_config():
    with open("config/project.yaml", "r") as f:
        return yaml.safe_load(f)

def load_raw_data():
    trends = pd.read_csv("data/raw/google_trends.csv", index_col=0, parse_dates=True)
    bcb = pd.read_csv("data/raw/bcb_data.csv", index_col=0, parse_dates=True)
    return trends, bcb

def transform_data(trends, bcb, config):
    # 1. Resample Trends to Monthly (Mean)
    trends_monthly = trends.resample('ME').mean()
    # Align index to start of month to match BCB usually
    trends_monthly.index = trends_monthly.index.to_period('M').to_timestamp()

    # BCB data is usually indexed at start of month. Let's ensure.
    bcb.index = pd.to_datetime(bcb.index)

    # Resample BCB to monthly mean if it has daily data (some series might come as daily/business daily)
    bcb = bcb.resample('ME').mean()

    # Align to start of month
    bcb.index = bcb.index.to_period('M').to_timestamp()

    # 2. Merge
    # Use inner join but be careful about date alignment
    df = pd.merge(trends_monthly, bcb, left_index=True, right_index=True, how='inner')

    print(f"Trends shape: {trends_monthly.shape}")
    print(f"BCB shape (resampled): {bcb.shape}")
    print(f"Merged shape: {df.shape}")

    # 3. Create Target "Lipstick Index"
    # Normalize keywords to 0-100 before averaging? Google Trends is already 0-100 relative to itself.
    # But different keywords might have different scales if fetched separately.
    # Since we mocked it or fetched in chunks, they might be disjoint.
    # For this exercise, we'll assume they are comparable or use "batom" as the main one.

    target_keywords = config['google_trends']['keywords']['target']
    # Ensure they exist in df
    available_targets = [k for k in target_keywords if k in df.columns]

    if available_targets:
        df['lipstick_index'] = df[available_targets].mean(axis=1)
    else:
        print("Warning: Target keywords not found. Using first column as proxy.")
        df['lipstick_index'] = df.iloc[:, 0]

    # 4. Feature Engineering

    # Lags for Explanatory Variables (Macro) -> to predict Lipstick?
    # Or Lags for Lipstick to see if it predicts Macro?
    # The hypothesis is: Lipstick signals something.
    # H1: "Consumer switches to cheap luxuries" -> Low Confidence/High Inflation -> High Lipstick.
    # So we want to see correlation between Lipstick(t) and Macro(t) or Macro(t-k).

    # We will generate lags for everything to allow exploration.

    features = list(df.columns)

    for col in features:
        # MoM
        df[f'{col}_mom'] = df[col].pct_change()
        # YoY
        df[f'{col}_yoy'] = df[col].pct_change(12)

        # Lags
        for lag in [1, 3, 6]:
            df[f'{col}_lag{lag}'] = df[col].shift(lag)

        # Rolling Mean 3M
        df[f'{col}_roll3m'] = df[col].rolling(3).mean()

    # Drop initial NaN
    df_clean = df.dropna()

    # Ensure all columns are numeric
    df_clean = df_clean.apply(pd.to_numeric, errors='coerce')
    df_clean = df_clean.dropna()

    return df_clean

def generate_data_dictionary(df):
    lines = ["# Data Dictionary", "", "| Column | Description |", "|---|---|"]
    for col in df.columns:
        desc = "Raw value"
        if "_mom" in col: desc = "Month-over-Month % change"
        if "_yoy" in col: desc = "Year-over-Year % change"
        if "_lag" in col: desc = f"Lagged value ({col.split('_lag')[-1]} months)"
        if "_roll3m" in col: desc = "3-Month Rolling Mean"
        lines.append(f"| {col} | {desc} |")

    with open("docs/data_dictionary.md", "w") as f:
        f.write("\n".join(lines))

def main():
    config = load_config()
    trends, bcb = load_raw_data()

    df_clean = transform_data(trends, bcb, config)

    output_path = "data/clean/dataset.csv"
    df_clean.to_csv(output_path)
    print(f"Saved clean data to {output_path}")

    generate_data_dictionary(df_clean)
    print("Generated data dictionary.")

if __name__ == "__main__":
    main()
