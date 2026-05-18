import sqlite3
import time

import pandas as pd
import streamlit as st

import plotly.express as px
import plotly.graph_objects as go

from streamlit_autorefresh import (
    st_autorefresh,
)

from app.research.lead_lag_research import (
    LeadLagResearch,
)

from app.research.predictive_signals import (
    PredictiveSignalsResearch,
)

from app.research.regime_analytics import (
    RegimeAnalytics,
)


# =========================================================
# page config
# =========================================================

st.set_page_config(
    page_title="Quantitative Market Intelligence",
    layout="wide",
)

# =========================================================
# auto refresh
# =========================================================

st_autorefresh(
    interval=3000,
    key="marketrefresh",
)

# =========================================================
# title
# =========================================================

st.title(
    "Quantitative Market Intelligence Dashboard"
)

st.caption(
    "Real-time arbitrage and market microstructure analytics"
)

# =========================================================
# database connection
# =========================================================

DB_PATH = (
    "/home/vagrant/arbitrage_data/market_data.db"
#    "market_data.db"
)

conn = sqlite3.connect(
    DB_PATH,
    check_same_thread=False,
)

# =========================================================
# datasets
# =========================================================

spread_df = pd.read_sql_query(
    """
    SELECT *
    FROM spreads
    ORDER BY timestamp ASC
    LIMIT 50000
    """,
    conn,
)

div_df = pd.read_sql_query(
    """
    SELECT *
    FROM divergences
    ORDER BY timestamp ASC
    LIMIT 50000
    """,
    conn,
)

vol_df = pd.read_sql_query(
    """
    SELECT *
    FROM volatility_snapshots
    ORDER BY timestamp ASC
    LIMIT 50000
    """,
    conn,
)

liq_df = pd.read_sql_query(
    """
    SELECT *
    FROM liquidity_snapshots
    ORDER BY timestamp ASC
    LIMIT 50000
    """,
    conn,
)

# =========================================================
# timestamps
# =========================================================

for df in [
    spread_df,
    div_df,
    vol_df,
    liq_df,
]:

    if not df.empty:

        df["timestamp"] = pd.to_datetime(
            df["timestamp"]
        )

# =========================================================
# divergence resampling
# =========================================================

if not div_df.empty:

    div_df = (
        div_df
        .set_index("timestamp")
        .resample("1s")
        .mean(numeric_only=True)
        .reset_index()
    )

# =========================================================
# rolling signals
# =========================================================

if not div_df.empty:

    div_df["rolling_divergence"] = (
        div_df["divergence_pct"]
        .rolling(20)
        .mean()
    )

    div_df["rolling_std"] = (
        div_df["divergence_pct"]
        .rolling(20)
        .std()
    )

    div_df["z_score"] = (
        div_df["divergence_pct"]
        /
        (
            div_df["rolling_std"]
            + 1e-9
        )
    )

# =========================================================
# research engines
# =========================================================

leadlag = LeadLagResearch()

signals = (
    PredictiveSignalsResearch()
)

regimes = (
    RegimeAnalytics()
)

# =========================================================
# quantitative metrics
# =========================================================

avg_persistence = (
    leadlag.average_persistence()
)

max_divergence = (
    leadlag.max_divergence()
)

liq_div_data = (
    signals.liquidity_vs_divergence()
)

liq_div_corr = (
    liq_div_data["correlation"]
)

vol_regimes = (
    regimes.volatility_regimes()
)

imbalance_regimes = (
    regimes.imbalance_regimes()
)

active_opportunities = 0

if not div_df.empty:

    active_opportunities = len(
        div_df[
            div_df["divergence_pct"] > 0.03
        ]
    )

# =========================================================
# top metrics
# =========================================================

st.subheader(
    "Core Quantitative Metrics"
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Average Persistence (ms)",
    f"{avg_persistence:,.2f}",
)

col2.metric(
    "Maximum Divergence %",
    f"{max_divergence:.6f}",
)

col3.metric(
    "Liquidity ↔ Divergence Corr",
    f"{liq_div_corr:.6f}",
)

col4.metric(
    "Active Opportunities",
    active_opportunities,
)

# =========================================================
# divergence chart
# =========================================================

st.subheader(
    "Cross-Exchange Arbitrage Divergences"
)

if not div_df.empty:

    fig = go.Figure()

    # -----------------------------------------------------
    # raw divergence
    # -----------------------------------------------------

    fig.add_trace(

        go.Scatter(

            x=div_df["timestamp"],

            y=div_df["divergence_pct"],

            mode="lines",

            name="Raw Divergence",
        )
    )

    # -----------------------------------------------------
    # rolling divergence
    # -----------------------------------------------------

    fig.add_trace(

        go.Scatter(

            x=div_df["timestamp"],

            y=div_df["rolling_divergence"],

            mode="lines",

            line=dict(
                width=4,
            ),

            name="Rolling Mean",
        )
    )

    # -----------------------------------------------------
    # profitable opportunities
    # -----------------------------------------------------

    profitable = div_df[
        div_df["divergence_pct"] > 0
    ]

    fig.add_trace(

        go.Scatter(

            x=profitable["timestamp"],

            y=profitable["divergence_pct"],

            mode="markers",

            marker=dict(
                size=9,
                color="green",
            ),

            name="Profitable Opportunity",
        )
    )

    # -----------------------------------------------------
    # negative divergence
    # -----------------------------------------------------

    negative = div_df[
        div_df["divergence_pct"] < 0
    ]

    fig.add_trace(

        go.Scatter(

            x=negative["timestamp"],

            y=negative["divergence_pct"],

            mode="markers",

            marker=dict(
                size=6,
                color="red",
            ),

            name="Negative Divergence",
        )
    )

    # -----------------------------------------------------
    # thresholds
    # -----------------------------------------------------

    fig.add_hline(
        y=0.03,
        line_dash="dash",
        line_color="green",
    )

    fig.add_hline(
        y=-0.03,
        line_dash="dash",
        line_color="red",
    )

    fig.update_layout(
        template="plotly_dark",
        height=650,
        xaxis_title="Time",
        yaxis_title="Divergence %",
    )

    st.plotly_chart(
        fig,
        width="stretch",
    )

# =========================================================
# z-score analytics
# =========================================================

st.subheader(
    "Volatility-Adjusted Divergence (Z-Score)"
)

if not div_df.empty:

    fig2 = px.line(

        div_df,

        x="timestamp",

        y="z_score",

        title="Z-Score Divergence",
    )

    fig2.update_layout(
        template="plotly_dark",
        height=500,
    )

    fig2.add_hline(
        y=2,
        line_dash="dash",
        line_color="green",
    )

    fig2.add_hline(
        y=-2,
        line_dash="dash",
        line_color="red",
    )

    st.plotly_chart(
        fig2,
        width="stretch",
    )

# =========================================================
# persistence distribution
# =========================================================

st.subheader(
    "Opportunity Persistence Distribution"
)

if not div_df.empty:

    fig3 = px.histogram(

        div_df,

        x="duration_ms",

        nbins=60,

        title="Persistence Duration",
    )

    fig3.update_layout(
        template="plotly_dark",
        height=500,
    )

    st.plotly_chart(
        fig3,
        width="stretch",
    )

# =========================================================
# spread distribution
# =========================================================

st.subheader(
    "Net Spread Distribution"
)

if not spread_df.empty:

    fig4 = px.histogram(

        spread_df,

        x="net_pct",

        nbins=60,

        title="Net Spread Distribution",
    )

    fig4.update_layout(
        template="plotly_dark",
        height=500,
    )

    st.plotly_chart(
        fig4,
        width="stretch",
    )

# =========================================================
# volatility regimes
# =========================================================

st.subheader(
    "Volatility Regimes"
)

if not vol_df.empty:

    fig5 = px.line(

        vol_df,

        x="timestamp",

        y="volatility",

        color="exchange",

        title="Exchange Volatility",
    )

    fig5.update_layout(
        template="plotly_dark",
        height=550,
    )

    st.plotly_chart(
        fig5,
        width="stretch",
    )

# =========================================================
# liquidity imbalance
# =========================================================

st.subheader(
    "Liquidity Imbalance"
)

if not liq_df.empty:

    fig6 = px.line(

        liq_df,

        x="timestamp",

        y="imbalance",

        color="exchange",

        title="Orderbook Imbalance",
    )

    fig6.update_layout(
        template="plotly_dark",
        height=550,
    )

    st.plotly_chart(
        fig6,
        width="stretch",
    )

# =========================================================
# liquidity shock detection
# =========================================================

st.subheader(
    "Liquidity Shock Detection"
)

if not liq_df.empty:

    shocks = liq_df[
        abs(
            liq_df["imbalance"]
        ) > 0.4
    ]

    fig7 = go.Figure()

    fig7.add_trace(

        go.Scatter(

            x=liq_df["timestamp"],

            y=liq_df["imbalance"],

            mode="lines",

            name="Imbalance",
        )
    )

    fig7.add_trace(

        go.Scatter(

            x=shocks["timestamp"],

            y=shocks["imbalance"],

            mode="markers",

            marker=dict(
                size=10,
                color="orange",
            ),

            name="Liquidity Shock",
        )
    )

    fig7.update_layout(
        template="plotly_dark",
        height=550,
    )

    st.plotly_chart(
        fig7,
        width="stretch",
    )

# =========================================================
# market regimes
# =========================================================

st.subheader(
    "Market Regimes"
)

col5, col6 = st.columns(2)

with col5:

    st.write(
        "### Volatility Regimes"
    )

    st.json(
        vol_regimes
    )

with col6:

    st.write(
        "### Liquidity Regimes"
    )

    st.json(
        imbalance_regimes
    )

# =========================================================
# venue leaderboard
# =========================================================

st.subheader(
    "Venue Leaderboard"
)

leaderboard = (
    leadlag.venue_leaderboard()
)

if leaderboard:

    leaderboard_df = pd.DataFrame(
        leaderboard
    )

    st.dataframe(
        leaderboard_df,
        width="stretch",
    )

# =========================================================
# latest opportunities
# =========================================================

st.subheader(
    "Latest Arbitrage Opportunities"
)

if not div_df.empty:

    latest = div_df.sort_values(
        "timestamp",
        ascending=False,
    ).head(100)

    st.dataframe(
        latest,
        width="stretch",
    )

# =========================================================
# raw data
# =========================================================

with st.expander(
    "Raw Liquidity Snapshots"
):

    if not liq_df.empty:

        st.dataframe(
            liq_df.tail(100),
            width="stretch",
        )

with st.expander(
    "Raw Volatility Snapshots"
):

    if not vol_df.empty:

        st.dataframe(
            vol_df.tail(100),
            width="stretch",
        )

# =========================================================
# footer
# =========================================================

st.caption(
    f"Last refreshed: {time.strftime('%Y-%m-%d %H:%M:%S')}"
)
