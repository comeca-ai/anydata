import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import statsmodels.api as sm
import yaml
import os

def load_data():
    return pd.read_csv("data/clean/dataset.csv", index_col=0, parse_dates=True)

def load_config():
    with open("config/project.yaml", "r") as f:
        return yaml.safe_load(f)

def run_eda(df):
    print("Running EDA...")
    desc = df.describe()
    desc.to_csv("reports/eda_stats.csv")

    # Correlation Matrix (Top level)
    # Filter for main columns to avoid clutter
    cols = [c for c in df.columns if "lag" not in c and "mom" not in c and "yoy" not in c]
    corr = df[cols].corr()

    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap='coolwarm')
    plt.title("Correlation Matrix (Levels)")
    plt.savefig("reports/correlation_matrix.png")
    plt.close()

def test_hypotheses(df, config):
    results = {}

    # Target: lipstick_index
    # We want to check correlations with lags.

    target = 'lipstick_index'

    # H1: Substitution (Inflation, Unemployment)
    # We expect Positive correlation with Inflation/Unemployment?
    # "Lipstick Effect": Economy Bad -> Lipstick Good.
    h1_proxies = ['ipca', 'unemployment']

    # H2: Mobility (Services Volume, Parties)
    # Economy Open -> Lipstick Good.
    # "post-covid revenge spending"
    h2_proxies = ['services_volume'] + config['google_trends']['keywords']['h2_mobility']
    # Filter only those present
    h2_proxies = [p for p in h2_proxies if p in df.columns]

    # H3: Digital (Tutorials)
    h3_proxies = config['google_trends']['keywords']['h3_digital']
    h3_proxies = [p for p in h3_proxies if p in df.columns]

    all_proxies = {'H1': h1_proxies, 'H2': h2_proxies, 'H3': h3_proxies}

    with open("reports/analysis_results.txt", "w") as f:
        f.write("Hypothesis Testing Results\n==========================\n\n")

        for h_name, proxies in all_proxies.items():
            f.write(f"Testing {h_name}...\n")
            for proxy in proxies:
                # Check correlation at different lags
                best_corr = 0
                best_lag = 0

                # Check lags 0, 1, 3, 6 of the Proxy predicting Target(t)
                # target(t) ~ proxy(t-k)

                # We already have lagged columns in df: {proxy}_lag{k}
                # We check correlation between target and {proxy}_lag{k}

                lags = [0, 1, 3, 6]
                for lag in lags:
                    if lag == 0:
                        col_name = proxy
                    else:
                        col_name = f"{proxy}_lag{lag}"

                    if col_name in df.columns:
                        corr = df[target].corr(df[col_name])
                        f.write(f"  {proxy} (Lag {lag}): Correlation = {corr:.4f}\n")
            f.write("\n")

def simple_modeling(df):
    # Simple OLS: Lipstick ~ IPCA_lag1 + Unemployment_lag1 + Services_lag1
    # Check if columns exist
    predictors = []
    candidates = ['ipca_lag1', 'unemployment_lag1', 'services_volume_lag1']
    for c in candidates:
        if c in df.columns:
            predictors.append(c)

    if not predictors:
        return

    X = df[predictors]
    # Ensure all data is numeric, drop rows with NaN in predictors or target
    data = pd.concat([df['lipstick_index'], X], axis=1).dropna()
    y = data['lipstick_index']
    X = data[predictors]

    # Force numeric conversion just in case
    y = y.apply(pd.to_numeric, errors='coerce')
    X = X.apply(pd.to_numeric, errors='coerce')

    # Drop any remaining NaNs
    data = pd.concat([y, X], axis=1).dropna()
    y = data['lipstick_index']
    X = data[predictors]

    X = sm.add_constant(X)

    model = sm.OLS(y, X).fit()
    with open("reports/model_summary.txt", "w") as f:
        f.write(model.summary().as_text())

def main():
    df = load_data()
    config = load_config()

    if not os.path.exists("reports"):
        os.makedirs("reports")

    run_eda(df)
    test_hypotheses(df, config)
    simple_modeling(df)
    print("Analysis complete. Check reports/ folder.")

if __name__ == "__main__":
    main()
