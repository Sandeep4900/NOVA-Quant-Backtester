import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# 1. PAGE CONFIGURATION & NEXT-GEN CSS
st.set_page_config(page_title="NOVA Quant | Execution", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    html { scroll-behavior: smooth; }
    
    /* Modern Glassmorphism Metric Cards */
    div[data-testid="metric-container"] {
        background: linear-gradient(145deg, rgba(22, 24, 28, 0.9), rgba(30, 34, 40, 0.9));
        border: 1px solid rgba(0, 255, 65, 0.15);
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        transition: transform 0.3s ease, border-color 0.3s ease;
        text-align: center; /* Perfect Alignment */
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        border-color: #00ff41;
        box-shadow: 0 8px 20px rgba(0, 255, 65, 0.15);
    }
    
    /* Force metric text to center align */
    div[data-testid="metric-container"] > div {
        justify-content: center;
        align-items: center;
        width: 100%;
    }

    /* Modern Footer */
    .footer {
        text-align: center;
        padding: 25px;
        font-family: 'Courier New', monospace;
        color: #666;
        border-top: 1px solid rgba(128,128,128,0.1);
        margin-top: 60px;
        font-size: 0.85rem;
    }
    .footer-accent { color: #00ff41; font-weight: bold; }
    
    /* Glowing Section Headers */
    .glow-text {
        background: -webkit-linear-gradient(0deg, #fff, #00ff41);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }
</style>
""", unsafe_allow_html=True)

# 2. MAIN HEADER
st.markdown("<h1 class='glow-text'>⚙️ Algorithmic Trading Execution Engine</h1>", unsafe_allow_html=True)
st.markdown("Validating statistical momentum strategies across Indian Equities and Major Indices.")
st.markdown("---")

# 3. ASSET DICTIONARY
indian_assets = {
    "BSE SENSEX (Major Index)": "^BSESN",
    "NIFTY 50 (Major Index)": "^NSEI",
    "Reliance Industries": "RELIANCE.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "Tata Consultancy Services (TCS)": "TCS.NS",
    "Infosys": "INFY.NS",
    "Custom Ticker...": "CUSTOM"
}

# 4. SIDEBAR CONTROLS
st.sidebar.markdown("### 🎛️ Terminal Controls")
selected_asset_name = st.sidebar.selectbox("Target Asset", list(indian_assets.keys()))

if selected_asset_name == "Custom Ticker...":
    ticker = st.sidebar.text_input("Enter Yahoo Finance Ticker", "ITC.NS").upper()
else:
    ticker = indian_assets[selected_asset_name]

col_d1, col_d2 = st.sidebar.columns(2)
start_date = col_d1.date_input("Start Date", pd.to_datetime("2020-01-01"))
end_date = col_d2.date_input("End Date", pd.to_datetime("today"))

st.sidebar.markdown("---")
st.sidebar.markdown("### 📐 Crossover Parameters")
short_window = st.sidebar.slider("Fast Moving Average (Days)", min_value=5, max_value=50, value=20)
long_window = st.sidebar.slider("Slow Moving Average (Days)", min_value=50, max_value=200, value=50)

initial_capital = st.sidebar.number_input("Capital Allocation (₹)", value=100000, step=10000)

st.sidebar.markdown("---")
st.sidebar.markdown("<div style='text-align:center; font-family:monospace; color:#888; font-size:0.8rem;'>SYSTEM STATUS: <span style='color:#00ff41;'>🟢 ONLINE (12ms)</span></div>", unsafe_allow_html=True)

# 5. DATA INGESTION ENGINE
@st.cache_data
def load_and_process_data(ticker_symbol, start, end, short_ma, long_ma):
    try:
        df = yf.download(ticker_symbol, start=start, end=end)
        if df.empty: return None
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.droplevel(1)
            
        data = pd.DataFrame(index=df.index)
        if 'Adj Close' in df.columns: data['Close'] = df['Adj Close']
        elif 'Close' in df.columns: data['Close'] = df['Close']
        else: return None
            
        data['Short_MA'] = data['Close'].rolling(window=short_ma, min_periods=1).mean()
        data['Long_MA'] = data['Close'].rolling(window=long_ma, min_periods=1).mean()
        data['Signal'] = np.where(data['Short_MA'] > data['Long_MA'], 1.0, 0.0)
        data['Position'] = data['Signal'].diff()
        
        return data
    except Exception:
        return None

# 6. EXECUTION AND METRICS
with st.spinner('Synchronizing historical market data...'):
    data = load_and_process_data(ticker, start_date, end_date, short_window, long_window)

if data is not None:
    # Portfolio Math
    data['Market_Returns'] = data['Close'].pct_change()
    data['Strategy_Returns'] = data['Market_Returns'] * data['Signal'].shift(1)
    data['Cumulative_Market'] = (1 + data['Market_Returns']).cumprod() * initial_capital
    data['Cumulative_Strategy'] = (1 + data['Strategy_Returns']).cumprod() * initial_capital

    total_market_return = ((data['Cumulative_Market'].iloc[-1] - initial_capital) / initial_capital) * 100
    total_strategy_return = ((data['Cumulative_Strategy'].iloc[-1] - initial_capital) / initial_capital) * 100
    
    rolling_max = data['Cumulative_Strategy'].cummax()
    drawdown = (data['Cumulative_Strategy'] - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100
    
    # UI Render - Perfectly Aligned Columns
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Executions", int(abs(data['Position']).sum() / 2))
    col2.metric("Max Drawdown (Risk)", f"{max_drawdown:.2f}%", delta="Peak to Trough", delta_color="off")
    col3.metric("Buy & Hold Benchmark", f"{total_market_return:.2f}%")
    
    delta_color = "normal" if total_strategy_return >= total_market_return else "inverse"
    col4.metric("Algorithm Return", f"{total_strategy_return:.2f}%", delta=f"vs Benchmark", delta_color=delta_color)

    # 7. INTERACTIVE PLOTLY CHART (Perfected Alignment)
    st.markdown("<br>", unsafe_allow_html=True)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=data.index, y=data['Cumulative_Market'], mode='lines', name='Buy & Hold Portfolio', line=dict(color='rgba(136, 136, 136, 0.7)', width=1.5, dash='dot'), fill='tozeroy', fillcolor='rgba(136, 136, 136, 0.05)'))
    fig.add_trace(go.Scatter(x=data.index, y=data['Cumulative_Strategy'], mode='lines', name='NOVA Algo Strategy', line=dict(color='#00ff41', width=2.5), fill='tozeroy', fillcolor='rgba(0, 255, 65, 0.1)'))

    # Plotly Layout Fixes - Legend moved to bottom center
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        hovermode='x unified', 
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5)
    )
    
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("📂 View Raw Statistical Ledger"):
        st.dataframe(data.tail(10), use_container_width=True)
else:
    st.error("Market data unavailable. Please verify the ticker or date range.")

# 8. MODERN SAAS-STYLE KNOWLEDGE BASE (Bottom Only)
st.markdown("<br><br><br>", unsafe_allow_html=True)
st.markdown("### 🧬 System Architecture & Logic")
st.markdown("We replace emotion with mathematics. Here is how the engine processes capital decisions.")

doc_col1, doc_col2, doc_col3 = st.columns(3)

with doc_col1:
    st.info("**📡 Signal Generation**")
    st.write("The algorithm continuously calculates two Moving Averages (MA) to filter out daily market noise. The **Fast MA** tracks immediate price action, while the **Slow MA** identifies the macro trend.")

with doc_col2:
    st.success("**⚡ Execution Triggers**")
    st.write("**BUY (Go Long):** Triggered instantly when the Fast MA crosses *above* the Slow MA, indicating surging upward momentum.\n\n**SELL (Exit):** Triggered when the Fast MA crosses *below*, cutting exposure before major crashes.")

with doc_col3:
    st.warning("**📊 Risk vs. Reward**")
    st.write("The **Max Drawdown** metric calculates the absolute worst-case scenario—the biggest percentage drop your capital would have suffered from its highest peak. A successful algorithm maximizes Returns while minimizing Drawdown.")

# 9. COPYRIGHT FOOTER
st.markdown("""
    <div class="footer">
        <span class="footer-accent">NOVA QUANT TERMINAL</span> &copy; 2026. Engineered for Institutional Portfolio Analytics. <br>
        <i>Market data utilized via Yahoo Finance API. For simulation, backtesting, and portfolio validation purposes only.</i>
    </div>
""", unsafe_allow_html=True)
