# ⚙️ NOVA Quant: Algorithmic Trading Execution Engine

A quantitative finance application that validates statistical momentum strategies across major Indian Equities (SENSEX, NIFTY 50) and blue-chip corporate assets.

## 📊 Business Value & Logic
This engine eliminates emotional trading by backtesting the **Moving Average Crossover** mathematical rule against years of historical Yahoo Finance data. 
* **Signal Generation:** Calculates dynamic Fast/Slow moving averages to identify macro and micro momentum shifts.
* **Risk Management Metrics:** Automatically calculates **Maximum Drawdown** to evaluate the absolute peak-to-trough historical risk exposure.
* **Benchmark Comparison:** Maps algorithmic execution returns directly against a standard Buy & Hold portfolio.

## 🛠️ Tech Stack Architecture
* **Backend:** Python 3 (Pandas, NumPy for vectorized matrix calculations)
* **Frontend:** Streamlit (Dynamic state-rendering UI)
* **Visualization:** Plotly Graph Objects (Interactive, responsive financial plotting)
* **Data Pipeline:** `yfinance` API integration for live market extraction.
