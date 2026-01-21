import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import yaml

def load_data():
    return pd.read_csv("data/clean/dataset.csv", index_col=0, parse_dates=True)

def load_config():
    with open("config/project.yaml", "r") as f:
        return yaml.safe_load(f)

def main():
    st.title("Lipstick Signals BR Dashboard")
    st.markdown("""
    This dashboard investigates the "Lipstick Effect" in Brazil using public data.
    The goal is to test 3 hypotheses regarding the increase in lipstick interest.
    """)

    df = load_data()
    config = load_config()

    # Sidebar
    st.sidebar.header("Configuration")
    show_raw = st.sidebar.checkbox("Show Raw Data")

    # 1. Overview
    st.header("1. The Lipstick Index")
    st.line_chart(df['lipstick_index'])
    st.caption("Evolution of 'Lipstick Index' (Proxy: Google Trends)")

    if show_raw:
        st.dataframe(df)

    # 2. Hypotheses
    st.header("2. Hypothesis Testing")

    tab1, tab2, tab3 = st.tabs(["H1: Substitution", "H2: Mobility", "H3: Digital"])

    with tab1:
        st.subheader("H1: Substitution Effect")
        st.markdown("Hypothesis: Economic downturn -> Higher Lipstick Interest.")

        col1, col2 = st.columns(2)
        with col1:
            st.line_chart(df[['lipstick_index', 'ipca', 'unemployment']])
        with col2:
            st.write("Correlation with IPCA (Inflation):")
            st.write(df['lipstick_index'].corr(df['ipca']))
            st.write("Correlation with Unemployment:")
            st.write(df['lipstick_index'].corr(df['unemployment']))

    with tab2:
        st.subheader("H2: Mobility & Events")
        st.markdown("Hypothesis: More parties/events -> Higher Lipstick Interest.")

        proxies = config['google_trends']['keywords']['h2_mobility']
        valid_proxies = [p for p in proxies if p in df.columns]

        if 'services_volume' in df.columns:
            valid_proxies.append('services_volume')

        st.line_chart(df[['lipstick_index'] + valid_proxies])

        # Correlation heatmap
        st.write("Correlation Heatmap:")
        corr = df[['lipstick_index'] + valid_proxies].corr()
        fig, ax = plt.subplots()
        sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax)
        st.pyplot(fig)

    with tab3:
        st.subheader("H3: Digital Influence")
        st.markdown("Hypothesis: Digital trends drive interest.")

        proxies = config['google_trends']['keywords']['h3_digital']
        valid_proxies = [p for p in proxies if p in df.columns]

        st.line_chart(df[['lipstick_index'] + valid_proxies])

        st.write("Correlation Heatmap:")
        corr = df[['lipstick_index'] + valid_proxies].corr()
        fig, ax = plt.subplots()
        sns.heatmap(corr, annot=True, cmap='coolwarm', ax=ax)
        st.pyplot(fig)

    # 3. Lags Analysis
    st.header("3. Lead/Lag Analysis")
    st.markdown("Which variable leads the others?")

    target = 'lipstick_index'
    predictor = st.selectbox("Select Predictor for Lag Analysis", [c for c in df.columns if c != target])

    max_lag = 6
    corrs = []
    lags = range(-max_lag, max_lag+1)

    for lag in lags:
        # if lag < 0: target leads predictor (predictor is lagged)
        # if lag > 0: predictor leads target (target is lagged?)
        # Actually: correlation(target(t), predictor(t-k))
        # k > 0: predictor leads target
        c = df[target].corr(df[predictor].shift(lag))
        corrs.append(c)

    lag_df = pd.DataFrame({'Lag': lags, 'Correlation': corrs})
    st.bar_chart(lag_df.set_index('Lag'))
    st.caption("Positive Lag (k>0) means Predictor(t-k) correlates with Target(t).")

if __name__ == "__main__":
    main()
