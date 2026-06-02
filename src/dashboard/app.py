import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
from src.config.config import Config
import os
import psycopg2
from urllib.parse import urlparse

POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://user:password@db:5432/sentix")

def get_db_conn():
    p = urlparse(POSTGRES_URL)
    return psycopg2.connect(
        host=p.hostname, port=p.port or 5432,
        dbname=p.path.lstrip("/"),
        user=p.username, password=p.password
    )

@st.cache_data(ttl=10)
def get_tickers_from_db():
    try:
        conn = get_db_conn()
        cur = conn.cursor()
        cur.execute("SELECT symbol, name FROM tickers WHERE active = TRUE ORDER BY id")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        st.error(f"Erreur BD : {e}")
        return [("QQQ", "Invesco QQQ ETF")]

def add_ticker_to_db(symbol, name):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tickers (symbol, name) VALUES (%s, %s) ON CONFLICT (symbol) DO UPDATE SET active = TRUE",
        (symbol.upper(), name)
    )
    conn.commit()
    cur.close()
    conn.close()

def deactivate_ticker_in_db(symbol):
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("UPDATE tickers SET active = FALSE WHERE symbol = %s", (symbol,))
    conn.commit()
    cur.close()
    conn.close()

# Page Config
st.set_page_config(
    page_title="SentixPredict | Pro-Grade Market Analysis",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Real Data
@st.cache_data(ttl=3600)
def load_real_data(ticker):
    file_path = os.path.join(Config.PROCESSED_DATA_PATH, f"{ticker}_processed.csv")
    if os.path.exists(file_path):
        df = pd.read_csv(file_path, index_col=0)
        df.index = pd.to_datetime(df.index)
        return df
    return None

def create_needle_gauge(value, label, color_theme):
    import numpy as np
    
    # Convert 0-100 value to angle (180 to 0 degrees)
    # 0 -> 180 deg (left), 100 -> 0 deg (right)
    angle = 180 - (value / 100 * 180)
    
    fig = go.Figure()

    # Background Gauge Colors (Semi-circle)
    steps = 100
    vals = [50/steps] * steps + [50] 
    
    # Piecewise Gradient: Red -> Yellow -> Green
    def get_color(i, n):
        # i from 0 to n-1
        # Crimson (#f23645), Yellow (#f1c40f), Emerald (#089981)
        if i < n/2:
            # Red to Yellow
            r1, g1, b1 = 242, 54, 69 
            r2, g2, b2 = 241, 196, 15
            ratio = i / (n/2)
        else:
            # Yellow to Green
            r1, g1, b1 = 241, 196, 15
            r2, g2, b2 = 8, 153, 129
            ratio = (i - n/2) / (n/2)
            
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        return f'rgb({r},{g},{b})'
    
    colors = [get_color(i, steps) for i in range(steps)] + ['rgba(0,0,0,0)']

    fig.add_trace(go.Pie(
        values=vals,
        marker=dict(colors=colors),
        hole=0.75,
        rotation=90,
        direction="clockwise",
        showlegend=False,
        textinfo="none",
        hoverinfo="none"
    ))

    # Fine Needle
    r_base = 0.02
    r_tip = 0.55 # Doesn't touch the rim (hole is 0.75, outer is 1.0, so 0.55 is well inside)
    
    x_tip = r_tip * np.cos(np.radians(angle))
    y_tip = r_tip * np.sin(np.radians(angle))
    
    # Base triangle for the needle
    x_base1 = r_base * np.cos(np.radians(angle + 90))
    x_base2 = r_base * np.cos(np.radians(angle - 90))
    y_base1 = r_base * np.sin(np.radians(angle + 90))
    y_base2 = r_base * np.sin(np.radians(angle - 90))
    
    fig.add_trace(go.Scatter(
        x=[x_base1, x_tip, x_base2],
        y=[y_base1, y_tip, y_base2],
        fill="toself",
        fillcolor="#d1d4dc",
        line=dict(color="#d1d4dc", width=1),
        mode='lines',
        showlegend=False,
        hoverinfo="none"
    ))
    
    # Add small center cap
    fig.add_trace(go.Scatter(
        x=[0], y=[0],
        marker=dict(size=10, color="#2962ff", line=dict(color="white", width=1)),
        showlegend=False,
        hoverinfo="none"
    ))

    fig.update_layout(
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1, 1]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.2, 1]),
        margin=dict(l=0, r=0, t=30, b=0),
        height=250,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        annotations=[
            dict(x=0, y=-0.15, text=f"<b>{label}</b>", showarrow=False, font=dict(size=22, color="white")),
            dict(x=-0.85, y=-0.1, text="BEAR", showarrow=False, font=dict(size=12, color="#f23645")),
            dict(x=0.85, y=-0.1, text="BULL", showarrow=False, font=dict(size=12, color="#089981"))
        ]
    )
    return fig

# Professional Theme & UI/UX (TradingView Style)
st.markdown('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,400,0,0" />', unsafe_allow_html=True)
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
[data-testid="stAppViewContainer"] { background-color: #131722 !important; color: #d1d4dc !important; }
[data-testid="stMainViewContainer"] { background-color: #131722 !important; }
[data-testid="stHeader"] { background-color: rgba(19, 23, 34, 0.8) !important; }
.stMetric { background-color: #1e222d !important; border-radius: 4px !important; padding: 15px !important; border: 1px solid #2a2e39 !important; }
[data-testid="stSidebar"] { background-color: #1e222d !important; border-right: 1px solid #2a2e39 !important; }
div.stButton > button, div.stButton > button:first-child, div.stButton > button:hover, div.stButton > button:active, div.stButton > button:focus { background-color: #2962ff !important; color: white !important; border-radius: 4px !important; width: 100% !important; border: none !important; font-weight: 600 !important; box-shadow: none !important; }
div.stButton > button:hover { background-color: #1e4bd8 !important; }
h1, h2, h3 { color: #f0f3fa !important; font-weight: 700 !important; }
.pro-icon { vertical-align: middle; margin-right: 8px; font-size: 20px; color: #2962ff; }
.card { background-color: #1e222d; padding: 24px; border-radius: 4px; border: 1px solid #2a2e39; margin-bottom: 20px; }
.stTextInput>div>div>input { background-color: #131722 !important; color: #d1d4dc !important; border: 1px solid #363a45 !important; }
"""
st.markdown(f"<style>{CUSTOM_CSS}</style>", unsafe_allow_html=True)

# Sidebar
st.sidebar.markdown(f"### <span class='material-symbols-outlined pro-icon'>settings</span> Settings", unsafe_allow_html=True)
ticker_rows = get_tickers_from_db()
ticker_symbols = [row[0] for row in ticker_rows]
ticker = st.sidebar.selectbox("Symbol", options=ticker_symbols, index=0)
api_url = os.getenv("API_URL", "http://localhost:8000")

st.sidebar.markdown("---")
st.sidebar.markdown(f"### <span class='material-symbols-outlined pro-icon'>add_circle</span> Ajouter un ticker", unsafe_allow_html=True)
with st.sidebar.form("add_ticker_form"):
    new_symbol = st.text_input("Symbole (ex: TSLA)").strip().upper()
    new_name   = st.text_input("Nom (ex: Tesla Inc.)")
    submitted  = st.form_submit_button("Ajouter")
    if submitted:
        if new_symbol:
            add_ticker_to_db(new_symbol, new_name)
            st.success(f"{new_symbol} ajouté !")
            st.cache_data.clear()
            st.rerun()
        else:
            st.warning("Entre un symbole.")

st.sidebar.markdown("---")
st.sidebar.markdown(f"### <span class='material-symbols-outlined pro-icon'>manage_search</span> Tickers actifs", unsafe_allow_html=True)
for symbol, name in ticker_rows:
    col1, col2 = st.sidebar.columns([3, 1])
    col1.write(f"**{symbol}** — {name}")
    if col2.button("✕", key=f"del_{symbol}"):
        deactivate_ticker_in_db(symbol)
        st.cache_data.clear()
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown(f"### <span class='material-symbols-outlined pro-icon'>layers</span> Pillars", unsafe_allow_html=True)
st.sidebar.checkbox("NLP Sentiment", value=True)
st.sidebar.checkbox("Technical Indicators", value=True)
st.sidebar.checkbox("Macro Data (FRED)", value=True)

# Main Header
df = load_real_data(ticker)

col_header1, col_header2 = st.columns([3, 1])
with col_header1:
    st.markdown(f"<h1><span class='material-symbols-outlined' style='font-size: 40px; color: #79c0ff; vertical-align: bottom;'>monitoring</span> {ticker} | SentixPredict Pro</h1>", unsafe_allow_html=True)
with col_header2:
    if 'run_inference' not in st.session_state:
        st.session_state.run_inference = False
    if st.button("🚀 Run Live Inference"):
        if df is None:
            # Déclencher le DAG Airflow automatiquement
            try:
                resp = requests.post(
                    "http://airflow:8080/api/v1/dags/sentix_pipeline/dagRuns",
                    json={"conf": {}},
                    auth=("admin", "admin"),
                    timeout=5
                )
                if resp.status_code in (200, 409):
                    st.success(f"Pipeline lancé pour **{ticker}** — données disponibles dans ~2 min. Recharge la page.")
                else:
                    st.error(f"Erreur Airflow ({resp.status_code}): {resp.text}")
            except Exception as e:
                st.error(f"Impossible de contacter Airflow : {e}")
        else:
            st.session_state.run_inference = True

# Layout: Chart + Analysis Sidebar
col_chart, col_side = st.columns([3, 1])

with col_chart:
    if df is not None:
        # Main Chart Container
        st.markdown("""<div class='card'>""", unsafe_allow_html=True)
        
        # Display the last 120 candles from real data
        plot_df = df.tail(120)
        
        fig = go.Figure(data=[go.Candlestick(
            x=plot_df.index,
            open=plot_df['Open'],
            high=plot_df['High'],
            low=plot_df['Low'],
            close=plot_df['Close'],
            increasing_line_color='#089981', 
            decreasing_line_color='#f23645',
            increasing_fillcolor='#089981',
            decreasing_fillcolor='#f23645'
        )])
        
        # Add Current Price Line
        last_price = plot_df['Close'].iloc[-1]
        fig.add_hline(y=last_price, line_dash="dash", line_color="#d1d4dc", 
                      annotation_text=f" {last_price:.2f}", 
                      annotation_position="right",
                      annotation_font=dict(color="white", size=12),
                      annotation_bgcolor="#2962ff")

        fig.update_layout(
            template="plotly_dark",
            plot_bgcolor='#131722',
            paper_bgcolor='#131722',
            margin=dict(l=10, r=80, t=30, b=10),
            xaxis_rangeslider_visible=False,
            height=500,
            yaxis=dict(side="right", gridcolor="#2a2e39", tickfont=dict(color="#868993"), zeroline=False),
            xaxis=dict(gridcolor="#2a2e39", tickfont=dict(color="#868993"), zeroline=False)
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # Fused Sentiment & Macro Row
        st.markdown(f"### <span class='material-symbols-outlined pro-icon'>psychology</span> Market Sentiment & Macro Indicators", unsafe_allow_html=True)
        sent_df = df.tail(40)
        
        sent_fig = go.Figure()
        
        # Sentiment Area
        sent_fig.add_trace(go.Scatter(x=sent_df.index, y=sent_df['sentiment_mean'], 
                                      fill='tozeroy', line_color='#2962ff', name="Sentiment Score", yaxis="y"))
        
        # Macro/Vol Indicator (Overlay)
        if 'Volatility' in sent_df.columns:
            sent_fig.add_trace(go.Scatter(x=sent_df.index, y=sent_df['Volatility'], 
                                          line=dict(color='#d29922', width=2), name="Market Volatility", yaxis="y2"))

        sent_fig.update_layout(
            template="plotly_dark",
            plot_bgcolor='#131722',
            paper_bgcolor='#131722',
            height=250,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#d1d4dc")),
            yaxis=dict(title="Sentiment", gridcolor="#2a2e39", tickfont=dict(color="#868993")),
            yaxis2=dict(title="Volatility", overlaying="y", side="right", showgrid=False, tickfont=dict(color="#d29922")),
            xaxis=dict(gridcolor="#2a2e39", tickfont=dict(color="#868993"))
        )
        st.plotly_chart(sent_fig, use_container_width=True)
    else:
        st.warning(f"Aucune donnée trouvée pour **{ticker}**.")
        st.info(f"Clique sur **🚀 Run Live Inference** pour lancer automatiquement l'ingestion de **{ticker}**.")

with col_side:
    st.markdown(f"### <span class='material-symbols-outlined pro-icon'>analytics</span> Signal", unsafe_allow_html=True)
    
    if st.session_state.run_inference and df is not None:
        try:
            # Use real data from the last row for features
            latest = df.iloc[-1]
            mock_features = {
                "Close": float(latest['Close']),
                "High": float(latest['High']),
                "Low": float(latest['Low']),
                "Open": float(latest['Open']),
                "Volume": float(latest['Volume']),
                "RSI": float(latest['RSI']),
                "MACD": float(latest['MACD']),
                "MACD_Signal": float(latest['MACD_Signal']),
                "ATR": float(latest['ATR']),
                "SMA_20": float(latest['SMA_20']),
                "SMA_50": float(latest['SMA_50']),
                "Volatility": float(latest['Volatility']),
                "sentiment_mean": float(latest['sentiment_mean'])
            }
            response = requests.post(f"{api_url}/predict", json={"ticker": ticker, "features": mock_features})
            if response.status_code == 200:
                data = response.json()
                label = data['label']
                prob = data['probability']
                
                # Gauge basée sur les probabilités pondérées
                # prob = [crush, correction, neutral, bullish]
                gauge_val = prob[0]*0 + prob[1]*33 + prob[2]*67 + prob[3]*100
                gauge_color = "#089981" if gauge_val >= 50 else "#f23645"

                # Custom Needle Gauge
                fig_gauge = create_needle_gauge(gauge_val, label, gauge_color)
                st.plotly_chart(fig_gauge, use_container_width=True)
                
                st.markdown(f"**Confidence Score**")
                st.progress(max(prob))
                st.write(f"Reliability: **{max(prob)*100:.1f}%**")
            else:
                st.error(f"API Error ({response.status_code})")
        except Exception as e:
            st.error(f"Engine Offline: {e}")
    else:
        st.info("Select a ticker and click 'Run Live Inference'.")

    st.markdown("---")
    st.markdown(f"### <span class='material-symbols-outlined pro-icon'>description</span> Analysis", unsafe_allow_html=True)
    if df is not None:
        latest = df.iloc[-1]
        st.write(f"- **Current RSI**: `{latest['RSI']:.2f}`")
        st.write(f"- **Trend**: {'Bullish' if latest['SMA_20'] > latest['SMA_50'] else 'Bearish'}")
        st.write(f"- **Sentiment**: {'Positive' if latest['sentiment_mean'] > 0 else 'Negative'}")

st.markdown("---")
st.markdown("<div style='text-align: center; color: #8b949e; font-size: 12px;'>SentixPredict Professional Suite | Academic Prototype v2.0</div>", unsafe_allow_html=True)
