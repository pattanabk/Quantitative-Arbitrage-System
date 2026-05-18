# Quantitative Market Intelligence Platform

Realtime multi-exchange cryptocurrency spot arbitrage and market microstructure analytics platform built with Python asyncio, WebSockets, SQLite, and Streamlit.

---

# Features

## Realtime Multi-Exchange Ingestion
- Binance orderbook streaming
- Bybit orderbook streaming
- Async WebSocket architecture
- Shared queue-based processing pipeline

## Market Microstructure Analytics
- Cross-exchange divergence detection
- Liquidity imbalance analytics
- Volatility regime tracking
- Spread persistence analytics
- Opportunity duration tracking

## Realtime Quantitative Dashboard
- Streamlit dashboard
- Plotly analytics
- Divergence visualization
- Z-score analytics
- Liquidity shock detection
- Venue leaderboard
- Historical spread analytics

## Database Persistence
- SQLite WAL mode
- Historical analytics storage
- Liquidity snapshots
- Volatility snapshots
- Divergence tracking
- Spread tracking

---

# Architecture

```text
WebSocket Exchanges
        ↓
Async Queue
        ↓
Realtime Orderbook Processor
        ↓
Quantitative Analytics Engine
        ↓
SQLite Persistence
        ↓
Streamlit Dashboard

Current Exchanges
Binance
Bybit

Architecture supports adding:

OKX
Kraken
Coinbase
MEXC
Hyperliquid
DeFi protocols
Technologies
Python 3.10+
asyncio
uvloop
websockets
SQLite
Streamlit
Plotly
Pandas
Pydantic


Create Virtual Environment
#python3 -m venv venv

Activate:

#source venv/bin/activate

Install Dependencies
#pip install -r requirements.txt

Run Realtime Ingestion
#python3 -m app.main

Run Dashboard
#streamlit run streamlit_app.py

