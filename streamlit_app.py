import streamlit as st

st.title("🎈 My new app")
st.write(
    "Let's start building! For help and inspiration, head over to [docs.streamlit.io](https://docs.streamlit.io/)."
)

Python
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import streamlit.components.v1 as components

# Page Config for Mobile
st.set_page_config(
    page_title="Mobile Breakout Screener",
    page_icon="📱",
    layout="centered"
)

# Custom Styling
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .metric-card {
        background-color: #1e222d;
        border: 1px solid #2a2e39;
        border-radius: 8px;
        padding: 12px;
        margin-top: 10px;
        margin-bottom: 10px;
        color: white;
    }
    .stButton>button {
        width: 100%;
        background-color: #2962ff;
        color: white;
        font-weight: bold;
        border-radius: 6px;
        height: 48px;
    }
</style>
""", unsafe_allow_html=True)

# Default Watchlist
DEFAULT_STOCKS = [
    "PARAS.NS", "HAL.NS", "MAZDOCK.NS", "NETWEB.NS", "63MOONS.NS", "ZENTEC.NS", "MIDHANI.NS",
    "BDL.NS", "BEL.NS", "COCHINSHIP.NS", "DATAPATTER.NS", "IDEAFORGES.NS", "KAYNES.NS",
    "TATAELXSI.NS", "KPITTECH.NS", "POLYCAB.NS", "DIXON.NS", "SUZLON.NS", "BHEL.NS"
]

@st.cache_data(ttl=300)
def fetch_and_analyze(symbol_list, vol_threshold, price_threshold):
    results = []
    progress_bar = st.progress(0)
    total = len(symbol_list)
    
    for i, symbol in enumerate(symbol_list):
        progress_bar.progress((i + 1) / total)
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period="60d")
            
            if len(df) < 20:
                continue
                
            current_close = df['Close'].iloc[-1]
            prev_close = df['Close'].iloc[-2]
            current_volume = df['Volume'].iloc[-1]
            avg_volume_20 = df['Volume'].iloc[-21:-1].mean()
            
            price_change_pct = ((current_close - prev_close) / prev_close) * 100
            vol_ratio = current_volume / avg_volume_20 if avg_volume_20 > 0 else 0
            sma_20 = df['Close'].iloc[-20:].mean()
            
            if vol_ratio >= vol_threshold and price_change_pct >= price_threshold:
                dip_low = round(min(current_close * 0.97, max(sma_20, current_close * 0.95)), 1)
                dip_high = round(current_close * 0.985, 1)
                breakout_entry = round(df['High'].iloc[-1] * 1.002, 1)
                
                stop_loss = round(min(df['Low'].iloc[-1], current_close * 0.94), 1)
                risk = current_close - stop_loss
                
                target1 = round(current_close + (risk * 1.5), 1)
                target2 = round(current_close + (risk * 2.5), 1)
                
                results.append({
                    "Symbol": symbol.replace(".NS", ""),
                    "LTP": round(current_close, 1),
                    "Change %": round(price_change_pct, 1),
                    "Vol": f"{round(vol_ratio, 1)}x",
                    "Dip Buy": f"₹{dip_low}-{dip_high}",
                    "Breakout": f"> ₹{breakout_entry}",
                    "Target 1": f"₹{target1}",
                    "Target 2": f"₹{target2}",
                    "SL": f"₹{stop_loss}"
                })
        except Exception:
            continue
            
    progress_bar.empty()
    return pd.DataFrame(results)

st.title("📱 Breakout Screener")

# Sidebar
st.sidebar.title("⚙️ Filter Options")
vol_mult = st.sidebar.slider("Min Volume Surge", 1.2, 5.0, 1.8, 0.1)
price_gain = st.sidebar.slider("Min Price Gain %", 0.5, 8.0, 1.5, 0.5)

if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()

if st.button("🚀 Scan Market Now"):
    st.session_state.df_results = fetch_and_analyze(DEFAULT_STOCKS, vol_mult, price_gain)

df_results = st.session_state.get("df_results", pd.DataFrame())

if not df_results.empty:
    st.success(f"Found {len(df_results)} Stocks!")
    
    # Mobile Friendly Tabs
    tab1, tab2 = st.tabs(["📊 Screener Table", "📈 Chart & Trade Setup"])
    
    with tab1:
        st.dataframe(df_results, use_container_width=True)
        
    with tab2:
        selected_stock = st.selectbox("Select Stock:", df_results["Symbol"].tolist())
        row = df_results[df_results["Symbol"] == selected_stock].iloc[0]
        
        st.markdown(f"""
        <div class="metric-card">
            <h3>🎯 {selected_stock} Setup</h3>
            <p><b>LTP:</b> ₹{row['LTP']} ({row['Change %']}%) | <b>Vol:</b> {row['Vol']}</p>
            <p>🟢 <b>Dip Buy:</b> {row['Dip Buy']}</p>
            <p>⚡ <b>Breakout Above:</b> {row['Breakout']}</p>
            <p>🎯 <b>Targets:</b> T1: {row['Target 1']} | T2: {row['Target 2']}</p>
            <p>🔴 <b>Stop Loss:</b> {row['SL']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # TradingView Mobile Widget
        tv_symbol = f"NSE:{selected_stock}"
        tv_widget = f"""
        <div class="tradingview-widget-container" style="height:420px;width:100%;">
          <div id="tv_chart" style="height:100%;width:100%;"></div>
          <script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script>
          <script type="text/javascript">
          new TradingView.widget({{
            "autosize": true,
            "symbol": "{tv_symbol}",
            "interval": "D",
            "timezone": "Asia/Kolkata",
            "theme": "dark",
            "style": "1",
            "locale": "in",
            "enable_publishing": false,
            "hide_top_toolbar": false,
            "save_image": false,
            "container_id": "tv_chart"
          }});
          </script>
        </div>
        """
        components.html(tv_widget, height=430)
else:
    st.info("Tap 'Scan Market Now' button to get live stock breakouts.")
