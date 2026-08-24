import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import pandas as pd

# 1. Configuration de la page
st.set_page_config(
    page_title="Macro Trading Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS
st.markdown("""
    <style>
    .main { padding: 1rem 2rem; }
    .stMetric { background-color: #1e222d; padding: 15px; border-radius: 10px; border: 1px solid #2a2e39; }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Dashboard Macro-Économique & Biais Fondamental")

# 2. Barre latérale - Sélection de l'actif
st.sidebar.header("⚙️ Configuration")
asset_options = {
    "XAU/USD (Or)": "GC=F",
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "NASDAQ 100": "^NDX",
    "S&P 500": "^GSPC",
    "BTC/USD (Bitcoin)": "BTC-USD"
}

selected_asset_label = st.sidebar.selectbox("Choisissez votre actif", list(asset_options.keys()))
ticker = asset_options[selected_asset_label]

timeframe = st.sidebar.selectbox("Unité de temps du graphique", ["1d", "1wk", "1mo", "1h"], index=0)
period = st.sidebar.selectbox("Période historique", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)

# 3. Récupération des données marché
@st.cache_data(ttl=300)
def load_market_data(symbol, p, i):
    try:
        df = yf.download(symbol, period=p, interval=i, progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception as e:
        st.error(f"Erreur lors du chargement des données : {e}")
        return pd.DataFrame()

data = load_market_data(ticker, period, timeframe)

# Top Bar Metric
if not data.empty:
    last_close = float(data['Close'].iloc[-1])
    prev_close = float(data['Close'].iloc[-2]) if len(data) > 1 else last_close
    change = last_close - prev_close
    pct_change = (change / prev_close) * 100
    
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Actif Sélectionné", selected_asset_label)
    col_m2.metric("Dernier Prix", f"{last_close:,.2f}")
    col_m3.metric("Variation", f"{change:+,.2f}", f"{pct_change:+.2f}%")
    col_m4.metric("Plus Haut (Période)", f"{data['High'].max():,.2f}")

# 4. Graphique Prix (Plotly Candlestick)
st.subheader(f"📈 Évolution du Cours — {selected_asset_label}")
if not data.empty:
    fig = go.Figure(data=[go.Candlestick(
        x=data.index,
        open=data['Open'],
        high=data['High'],
        low=data['Low'],
        close=data['Close'],
        name=selected_asset_label
    )])
    fig.update_layout(
        template="plotly_dark",
        height=480,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_rangeslider_visible=False,
        paper_bgcolor="#0e1117",
        plot_bgcolor="#1e222d"
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# 5. Section Biais Fondamental & Notes
c_bias, c_notes = st.columns([1, 1])

with c_bias:
    st.subheader("🎯 Synthèse du Biais Directionnel")
    st.caption("Définissez votre analyse fondamentale ou ajustez les biais CT et LT.")
    
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        bias_ct = st.selectbox("Biais Court Terme (CT)", ["🟢 BULLISH", "🔴 BEARISH", "⚪ NEUTRAL"], index=0)
    with col_b2:
        bias_lt = st.selectbox("Biais Long Terme (LT)", ["🟢 BULLISH", "🔴 BEARISH", "⚪ NEUTRAL"], index=0)
    
    st.markdown("### 📋 Facteurs Fondamentaux Clés")
    st.markdown("- **Politique Monétaire :** Anticipations de taux des banques centrales (FED / BCE / BOE).\n- **Inflation & Emploi :** Données macro clés (CPI, PCE, NFP).\n- **Sentiment de Risque :** *Risk-On* (Appétit pour le risque) vs *Risk-Off* (Valeur refuge).")

with c_notes:
    st.subheader("📝 Vos Notes de Trading & Niveaux Clés")
    user_notes = st.text_area(
        "Notes d'analyse fondamentale et technique :",
        height=180,
        placeholder="Renseignez ici vos zones de support/résistance, le résumé du dernier discours Fed/BCE, ou vos objectifs de prix..."
    )
    st.info("💡 Vos notes restent affichées pendant toute votre session d'analyse.")

st.divider()

# 6. Actualités & Calendrier Économique
c_news, c_cal = st.columns(2)

with c_news:
    st.subheader("📰 Actualités & Fil d'Information")
    st.caption(f"Articles et mises à jour en lien avec {selected_asset_label}")
    st.markdown("- **[Macro]** Les investisseurs scrutent les prochaines annonces de la réserve fédérale.\n- **[Marché]** Volatilité accrue avant la publication des données sur l'inflation.\n- **[Banques Centrales]** Déclarations prudentes sur la trajectoire des taux d'intérêt.\n- **[Analyse]** Test de niveaux de liquidité majeurs sur l'unité de temps journalière.")

with c_cal:
    st.subheader("📅 Événements Économiques Majeurs")
    st.caption("Principales annonces à fort impact (High Impact)")
    
    cal_df = pd.DataFrame([
        {"Heure": "14:30", "Devise": "USD", "Événement": "Indice des prix à la consommation (CPI)", "Impact": "🔴 High", "Prévision": "+0.2%"},
        {"Heure": "16:00", "Devise": "USD", "Événement": "Confiance des consommateurs", "Impact": "🟡 Medium", "Prévision": "104.5"},
        {"Heure": "20:00", "Devise": "USD", "Événement": "Procès-verbal de la réunion du FOMC", "Impact": "🔴 High", "Prévision": "-"},
        {"Heure": "08:00", "Devise": "EUR", "Événement": "Discours de la Présidente de la BCE", "Impact": "🔴 High", "Prévision": "-"}
    ])
    st.dataframe(cal_df, hide_index=True, use_container_width=True)
