import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import pandas as pd
import requests
from datetime import datetime, timedelta
import numpy as np

st.set_page_config(
    page_title="ETF Compass",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Sora:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Sora', sans-serif; }
.stApp { background: #0f0f0f; color: #e8e8e0; }
section[data-testid="stSidebar"] { background: #141414; border-right: 1px solid #2a2a2a; }
section[data-testid="stSidebar"] * { color: #e8e8e0 !important; }
section[data-testid="stSidebar"] .stSelectbox div, 
section[data-testid="stSidebar"] .stRadio div { color: #e8e8e0 !important; }

.metric-row { display: flex; gap: 0.75rem; margin-bottom: 1.2rem; flex-wrap: wrap; }
.metric-card { flex: 1; min-width: 130px; background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 10px; padding: 1rem 1.2rem; }
.metric-card .label { font-size: 0.68rem; letter-spacing: 0.1em; text-transform: uppercase; color: #666; margin-bottom: 6px; }
.metric-card .value { font-family: 'DM Mono', monospace; font-size: 1.4rem; font-weight: 500; color: #e8e8e0; }
.metric-card .sub { font-size: 0.74rem; color: #666; margin-top: 3px; }
.metric-card.green .value { color: #4ade80; }
.metric-card.green { border-color: #1a3a2a; }
.metric-card.red .value { color: #f87171; }
.metric-card.red { border-color: #3a1a1a; }
.metric-card.amber .value { color: #fbbf24; }
.metric-card.amber { border-color: #3a2a0a; }

.section-title { font-size: 0.8rem; font-weight: 600; color: #666; letter-spacing: 0.12em; text-transform: uppercase; margin: 1.8rem 0 0.8rem; }

.tip-box { background: #1a1500; border: 1px solid #3a2e00; border-radius: 8px; padding: 0.9rem 1.1rem; font-size: 0.86rem; color: #d4a800; margin: 0.8rem 0; line-height: 1.6; }
.tip-box.green { background: #001a0a; border-color: #003a1a; color: #4ade80; }
.tip-box.red { background: #1a0000; border-color: #3a0000; color: #f87171; }

.explainer { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 10px; padding: 1.2rem 1.4rem; margin-bottom: 0.8rem; }
.explainer h4 { margin: 0 0 0.5rem; font-size: 0.95rem; font-weight: 600; color: #e8e8e0; }
.explainer p { margin: 0; font-size: 0.85rem; color: #999; line-height: 1.7; }

.news-item { background: #1a1a1a; border: 1px solid #2a2a2a; border-left: 3px solid #333; border-radius: 8px; padding: 0.8rem 1rem; margin-bottom: 0.6rem; transition: border-left-color 0.2s; }
.news-item:hover { border-left-color: #fbbf24; }
.news-title { font-size: 0.86rem; color: #e8e8e0; line-height: 1.5; margin-bottom: 4px; }
.news-meta { font-family: 'DM Mono', monospace; font-size: 0.7rem; color: #555; }
.news-source { color: #fbbf24; }

.panic-meter { background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 10px; padding: 1.2rem; margin: 0.8rem 0; }
.panic-label { font-size: 0.72rem; letter-spacing: 0.1em; text-transform: uppercase; color: #666; margin-bottom: 8px; }
.panic-bar-bg { background: #2a2a2a; border-radius: 999px; height: 8px; width: 100%; }
.panic-bar { border-radius: 999px; height: 8px; transition: width 0.5s; }

.stButton > button { background: #1a1a1a; color: #e8e8e0; border: 1px solid #333; border-radius: 8px; font-family: 'Sora', sans-serif; font-weight: 600; font-size: 0.85rem; padding: 0.5rem 1.2rem; }
.stButton > button:hover { background: #252525; border-color: #555; }

div[data-testid="stDataFrame"] { background: #1a1a1a; border-radius: 8px; }
.stSelectbox > div > div { background: #1a1a1a !important; color: #e8e8e0 !important; border-color: #333 !important; }
.stNumberInput > div > div > input { background: #1a1a1a !important; color: #e8e8e0 !important; border-color: #333 !important; }
.stDateInput > div > div > input { background: #1a1a1a !important; color: #e8e8e0 !important; border-color: #333 !important; }
.stSlider > div { color: #e8e8e0 !important; }
label { color: #999 !important; font-size: 0.82rem !important; }
.stRadio label { color: #e8e8e0 !important; font-size: 0.88rem !important; }
p, .stMarkdown { color: #999; }
h1, h2, h3 { color: #e8e8e0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Tickers by sector ─────────────────────────────────────────────────────────
SECTORS = {
    "🌐 Broad Market": {
        "VOO — S&P 500": "VOO",
        "VTI — Total US Market": "VTI",
        "SCHB — Broad US Market": "SCHB",
        "VT — Total World Market": "VT",
    },
    "💻 Tech / Nasdaq": {
        "QQQM — Nasdaq-100": "QQQM",
        "SMH — Semiconductors": "SMH",
        "SOXX — Semiconductor ETF": "SOXX",
        "ARTY — Innovation ETF": "ARTY",
    },
    "⚡ Energy / Industrial": {
        "GEV — GE Vernova": "GEV",
        "CEG — Constellation Energy": "CEG",
        "BE — Bloom Energy": "BE",
    },
    "📈 Individual Stocks": {
        "AMD — Advanced Micro Devices": "AMD",
        "AMZN — Amazon": "AMZN",
    },
    "💰 Dividend / Income": {
        "SCHD — Dividend ETF": "SCHD",
        "ZEM — Emerging Markets": "ZEM",
    },
}

ALL_TICKERS = {}
for sector_tickers in SECTORS.values():
    ALL_TICKERS.update(sector_tickers)

MARKET_EVENTS = {
    "2015-12-16": ("Fed Liftoff (First hike)", "The Federal Reserve raised interest rates for the first time in nearly a decade (+0.25%), ending the zero-rate policy from the 2008 financial crisis. This caused temporary volatility as markets adjusted to tightening monetary liquidity."),
    "2016-06-23": ("Brexit Shockwave", "The United Kingdom unexpectedly voted to leave the European Union. Global markets crashed violently over two days out of fear of Eurozone instability, but soon staging a V-shaped recovery."),
    "2016-11-08": ("2016 US Election Win", "Donald Trump won the presidential election. Wall Street futures plunged 5% overnight in panic, but markets dramatically reversed the next morning to finish green, sparking a long-term 'Trump Rally' driven by corporate tax cut and deregulation expectations."),
    "2018-02-05": ("Volmageddon VIX Spike", "A sudden jump in inflation data triggered automated selling. The VIX volatility index experienced its largest single-day spike in history, wiping out short-volatility products and dropping the S&P 500 by over 4% in a single session."),
    "2018-12-24": ("Christmas Eve Meltdown", "Driven by worries over aggressive Fed interest rate hikes and intensifying US-China trade war tariffs, the S&P 500 sank to the brink of a formal bear market (-20% from highs) during an illiquid holiday session, marking a major local bottom."),
    "2019-07-31": ("First Rate Cut Since 2008", "The Fed implemented an 'insurance cut' of 0.25% to protect the economy against slowing global growth and trade wars. Broad market ETFs climbed as policy turned accommodative again."),
    "2020-02-20": ("COVID-19 Market Crash", "The rapid global spread of COVID-19 triggered the fastest descent into a bear market in stock history. Worldwide lockdowns completely halted economic output, triggering a cascade of forced selling across all asset classes."),
    "2020-03-23": ("Fed Unlimited QE Bazooka", "The Federal Reserve announced unlimited quantitative easing (buying bonds) to keep the credit system moving. This historic injection of liquidity marked the exact structural bottom of the pandemic crash, starting an epic bull run."),
    "2021-11-22": ("Tech / Growth Peak", "Fed Chair Jerome Powell was renominated and shifted to an aggressively hawkish stance, officially retiring the word 'transitory' regarding inflation. Highly valued growth stocks and tech ETFs like QQQM began a painful structural repricing."),
    "2022-01-01": ("Fed signals rate hikes", "The Federal Reserve signalled it would begin raising interest rates to fight inflation hitting 40-year highs. Growth stocks and tech-heavy ETFs sold off hard as higher rates reduce the present value of future earnings."),
    "2022-03-16": ("First rate hike +0.25%", "Fed raised rates for the first time since 2018. Markets initially rallied ('buy the news') but the broader downtrend continued as investors priced in more hikes ahead."),
    "2022-06-15": ("Mega hike +0.75%", "The Fed raised by 0.75% — the largest single hike since 1994 — after CPI inflation hit 8.6%. QQQM and tech ETFs dropped sharply as rate-sensitive growth stocks repriced."),
    "2022-09-21": ("3rd consecutive 0.75% hike", "Fed delivered its third straight 0.75% hike. Chair Powell said the Fed would keep hiking until inflation was clearly under control, crushing hopes of a 'pivot'. Markets hit 2022 lows."),
    "2022-10-13": ("CPI inflation peaks at 9.1%", "US CPI hit a 40-year high of 9.1%. Paradoxically, markets rallied strongly after this print as investors bet inflation had peaked and the Fed would slow hikes. This marked the bottom for many ETFs."),
    "2023-03-10": ("SVB bank collapse", "Silicon Valley Bank collapsed in 48 hours — the second largest US bank failure ever. Contagion fears spread to other regional banks. The Fed stepped in with emergency measures, stabilising markets within days."),
    "2023-05-03": ("Fed signals pause", "After 10 consecutive rate hikes, the Fed signalled it may pause. Markets rallied as the end of the hiking cycle came into view. Tech and growth ETFs recovered strongly."),
    "2023-07-26": ("Last rate hike of cycle", "Fed raised rates to 5.25–5.50%, the highest in 22 years, but signalled this was likely the last. Risk assets rallied on hopes of eventual cuts."),
    "2024-09-18": ("First rate cut -0.50%", "Fed cut rates by 0.50% — larger than expected — citing cooling inflation and labour market concerns. Broad market ETFs rallied. This began the rate-cutting cycle."),
    "2024-11-05": ("US Election — Trump wins", "Donald Trump won the US presidential election. Markets initially rallied strongly on expectations of deregulation and tax cuts. Some sectors (energy, financials) surged; others (renewables) fell."),
    "2025-01-20": ("Trump inauguration", "Trump's second term began. Executive orders on tariffs, immigration, and energy policy created near-term uncertainty, with markets pricing in inflation risk from trade barriers."),
    "2025-04-02": ("Liberation Day tariffs", "Trump announced sweeping tariffs on imports from most countries, calling it 'Liberation Day'. Global markets fell sharply — one of the worst single-day drops since COVID. Supply chain and inflation fears reignited."),
}

# ── Helpers ───────────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def get_price_data(ticker, period):
    df = yf.Ticker(ticker).history(period=period)
    return df

@st.cache_data(ttl=300)
def get_full_history(ticker, start):
    return yf.Ticker(ticker).history(start=start)

@st.cache_data(ttl=600)
def get_news(ticker):
    try:
        t = yf.Ticker(ticker)
        news = t.news
        return news[:12] if news else []
    except:
        return []

def fmt_pct(v):
    return f"{'+'if v>=0 else ''}{v:.2f}%"

def fmt_money(v):
    return f"${v:,.2f}"

def send_telegram(token, chat_id, message):
    try:
        # CORRECTED: It now dynamically uses the 'token' variable
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        r = requests.post(url, data={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}, timeout=5)
        return r.status_code == 200
    except Exception as e:
        st.error(f"Debug info: {e}") # This will show you exactly what went wrong if it fails again
        return False

def get_panic_level(from_high_pct):
    v = abs(from_high_pct)
    if v < 3:   return "green",  "Near all-time high — no panic needed", v/20
    if v < 8:   return "amber",  "Minor pullback — totally normal", v/20
    if v < 15:  return "amber",  "Moderate dip — possible DCA opportunity", v/20
    if v < 25:  return "red",    "Significant correction — stay calm, zoom out", min(v/20, 1)
    return "red", "Major crash territory — historically great buying zones", 1.0

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧭 ETF Compass")
    st.markdown("<small style='color:#444'>Panic-proof investing for everyone</small>", unsafe_allow_html=True)
    st.divider()

    page = st.radio("Navigate", [
        "📈 Price Chart",
        "🧮 DCA Calculator",
        "📰 News Feed",
        "📚 ETF Explained",
        "🔔 Telegram Alerts",
    ], label_visibility="collapsed")

    st.divider()

    selected_sector = st.selectbox("Sector", list(SECTORS.keys()))
    sector_tickers  = SECTORS[selected_sector]
    selected_label  = st.selectbox("Ticker", list(sector_tickers.keys()))
    ticker          = sector_tickers[selected_label]

    period_map = {"1 week":"5d","1 month":"1mo","3 months":"3mo","6 months":"6mo","1 year":"1y","2 years":"2y","3 years":"3y","5 years":"5y","10 years":"10y","Max":"max"}
    selected_period_label = st.selectbox("Time period", list(period_map.keys()), index=5)
    period = period_map[selected_period_label]

    st.divider()
    st.markdown("<small style='color:#444'>Data: Yahoo Finance · Not financial advice</small>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — Price Chart
# ══════════════════════════════════════════════════════════════════════════════
if page == "📈 Price Chart":
    df = get_price_data(ticker, period)

    if df.empty:
        st.error("Could not load data. Check the ticker or try again.")
        st.stop()

    current_price = df["Close"].iloc[-1]
    start_price   = df["Close"].iloc[0]
    total_return  = (current_price - start_price) / start_price * 100
    high          = df["Close"].max()
    low           = df["Close"].min()
    from_high     = (current_price - high) / high * 100
    from_low      = (current_price - low)  / low  * 100

    # ── Metrics ──
    st.markdown(f"<div class='section-title'>{ticker} — price overview</div>", unsafe_allow_html=True)
    ret_color = "green" if total_return >= 0 else "red"
    fh_color  = "green" if from_high > -5 else ("amber" if from_high > -15 else "red")

    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-card">
            <div class="label">Current price</div>
            <div class="value">{fmt_money(current_price)}</div>
            <div class="sub">15-min delayed</div>
        </div>
        <div class="metric-card {ret_color}">
            <div class="label">Return ({selected_period_label})</div>
            <div class="value">{fmt_pct(total_return)}</div>
            <div class="sub">vs period start</div>
        </div>
        <div class="metric-card {fh_color}">
            <div class="label">From period high</div>
            <div class="value">{fmt_pct(from_high)}</div>
            <div class="sub">drawdown</div>
        </div>
        <div class="metric-card green">
            <div class="label">From period low</div>
            <div class="value">{fmt_pct(from_low)}</div>
            <div class="sub">recovery</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Panic meter ──
    panic_color, panic_msg, panic_fill = get_panic_level(from_high)
    bar_color = {"green":"#4ade80","amber":"#fbbf24","red":"#f87171"}[panic_color]
    st.markdown(f"""
    <div class="panic-meter">
        <div class="panic-label">Panic meter — {ticker}</div>
        <div class="panic-bar-bg"><div class="panic-bar" style="width:{panic_fill*100:.0f}%;background:{bar_color}"></div></div>
        <div style="margin-top:8px;font-size:0.83rem;color:{bar_color}">{panic_msg}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Chart ──
    fig = go.Figure()

    # Candlestick toggle
    chart_type = st.radio("Chart style", ["Line", "Candlestick"], horizontal=True, label_visibility="collapsed")

    if chart_type == "Candlestick":
        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df["Open"], high=df["High"],
            low=df["Low"],   close=df["Close"],
            name=ticker,
            increasing_line_color="#4ade80",
            decreasing_line_color="#f87171",
            increasing_fillcolor="#4ade80",
            decreasing_fillcolor="#f87171",
        ))
    else:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["Close"],
            mode="lines", name=ticker,
            line=dict(color="#fbbf24", width=2),
            # REMOVED fill="tozeroy" so the Y-axis correctly auto-scales to the micro-trends
            hovertemplate="<b>%{x|%d %b %Y}</b><br>$%{y:.2f}<extra></extra>"
        ))

    # ── Dynamic Event Overlay Pipeline ──
    start_date = df.index[0].date()
    end_date   = df.index[-1].date()
    shapes, annotations = [], []

    combined_events = {}
    for date_str, (short_label, explanation) in MARKET_EVENTS.items():
        combined_events[date_str] = (short_label, explanation)

    ticker_news = get_news(ticker)
    for item in ticker_news:
        title  = item.get("content", {}).get("title", item.get("title", "No title"))
        source = item.get("content", {}).get("provider", {}).get("displayName", item.get("publisher", "Unknown"))
        pub_ts = item.get("content", {}).get("pubDate", "")
        
        if not pub_ts and "publishTime" in item:
            try:
                pub_ts = datetime.fromtimestamp(item["publishTime"]).strftime("%Y-%m-%d")
            except:
                pass
                
        if pub_ts:
            date_str = pub_ts[:10]
            try:
                clean_short_label = f"News: {title[:22]}..."
                detailed_explanation = f"Live Ticker News Headline via {source}: \"{title}\". This represents localized sentiment shifts impacting recent market trajectories."
                
                if date_str not in combined_events:
                    combined_events[date_str] = (clean_short_label, detailed_explanation)
            except:
                pass

    # Counter to stagger the annotation heights so they don't overlap in a messy cluster
    annotation_counter = 0

    for date_str, (short_label, _) in combined_events.items():
        try:
            event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            if start_date <= event_date <= end_date:
                mask = df.index.date >= event_date
                if mask.any():
                    idx  = df[mask].index[0]
                    yval = df.loc[idx, "Close"]
                    
                    # Stagger the vertical offset (-40, -80, -120) to prevent text collision
                    ay_offset = -40 - (40 * (annotation_counter % 3))
                    annotation_counter += 1

                    shapes.append(dict(
                        type="line", x0=idx, x1=idx,
                        y0=df["Close"].min()*0.995, y1=yval,
                        line=dict(color="rgba(251,191,36,0.3)", width=1, dash="dot")
                    ))
                    annotations.append(dict(
                        x=idx, y=yval,
                        text=f"📌 {short_label}",
                        showarrow=True, arrowhead=2,
                        arrowsize=0.7, arrowcolor="#555",
                        font=dict(size=10, color="#e8e8e0"),
                        bgcolor="rgba(26,26,26,0.92)",
                        bordercolor="#444", borderwidth=1, borderpad=5,
                        ax=0, ay=ay_offset, standoff=6,
                    ))
        except:
            pass

    fig.update_layout(
        shapes=shapes,
        annotations=annotations,
        plot_bgcolor="#111",
        paper_bgcolor="#111",
        margin=dict(l=0, r=0, t=10, b=0),
        height=460,
        xaxis=dict(
            showgrid=False,
            tickfont=dict(family="DM Mono", size=10, color="#555"),
            rangeslider=dict(visible=False), # REMOVED clunky range slider
            rangeselector=dict(
                bgcolor="#1a1a1a",
                activecolor="#333",
                bordercolor="#2a2a2a",
                font=dict(color="#999", size=11),
                buttons=[
                    dict(count=7,  label="1W", step="day",   stepmode="backward"),
                    dict(count=1,  label="1M", step="month", stepmode="backward"),
                    dict(count=3,  label="3M", step="month", stepmode="backward"),
                    dict(count=6,  label="6M", step="month", stepmode="backward"),
                    dict(count=1,  label="1Y", step="year",  stepmode="backward"),
                    dict(count=3,  label="3Y", step="year",  stepmode="backward"),
                    dict(count=5,  label="5Y", step="year",  stepmode="backward"),
                    dict(count=10, label="10Y", step="year", stepmode="backward"),
                    dict(step="all", label="All"),
                ],
            ),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#1e1e1e",
            tickprefix="$",
            tickfont=dict(family="DM Mono", size=10, color="#555"),
            autorange=True, # Forces plot to fit only the current price variance
            fixedrange=False,
        ),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#1a1a1a", font_color="#e8e8e0", bordercolor="#333"),
        # Removed dragmode="zoom" so trackpad scroll works smoothly
    )

    # ADDED config={'scrollZoom': True} so you can use trackpad/mousewheel to zoom easily
    st.plotly_chart(fig, use_container_width=True, config={'scrollZoom': True, 'displayModeBar': False})
    st.caption("📌 Hover over pins to see what caused price moves · Use two fingers on trackpad to zoom in/out")

    # ── Event explainer ──
    st.markdown("<div class='section-title'>what happened at each pin?</div>", unsafe_allow_html=True)

    visible_events = []
    for date_str, (short_label, explanation) in combined_events.items():
        try:
            event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            if start_date <= event_date <= end_date:
                visible_events.append((date_str, short_label, explanation))
        except:
            pass

    if visible_events:
        for date_str, short_label, explanation in visible_events:
            with st.expander(f"📌 {date_str} — {short_label}"):
                st.markdown(f"<p style='color:#999;font-size:0.88rem;line-height:1.7'>{explanation}</p>", unsafe_allow_html=True)
    else:
        st.markdown("<p style='color:#555;font-size:0.85rem'>No pinned events in this time range. Try altering your timeline views.</p>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — DCA Calculator
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🧮 DCA Calculator":
    st.markdown("<div class='section-title'>dollar-cost averaging calculator</div>", unsafe_allow_html=True)

    st.markdown("""<div class="explainer"><h4>How this works</h4>
    <p>Enter how much you invest and how often. The calculator shows what you'd actually have today
    if you had started on any date — and projects forward based on the ETF's own historical average return.
    The projection is honest: it shows a range, not a magic number.</p></div>""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        freq = st.selectbox("Investment frequency", ["Daily", "Weekly", "Monthly"])
        amount = st.number_input(f"Amount per {freq.lower()} (USD)", min_value=1, max_value=50000, value=200, step=10)
    with col2:
        start_date_input = st.date_input("Start date",
            value=datetime.today() - timedelta(days=365*2),
            min_value=datetime(2010, 1, 1),
            max_value=datetime.today())
        lump_sum = st.number_input("Compare lump sum ($)", min_value=0, max_value=500000, value=0, step=100)
    with col3:
        projection_months = st.slider("Project forward (months)", min_value=1, max_value=60, value=12)
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"<div style='color:#555;font-size:0.8rem'>Projection uses {ticker}'s own historical avg return · Not a guarantee</div>", unsafe_allow_html=True)

    df_full = get_full_history(ticker, start_date_input.strftime("%Y-%m-%d"))

    if df_full.empty:
        st.warning("No data for that date range.")
        st.stop()

    freq_map = {"Daily": "B", "Weekly": "W-MON", "Monthly": "MS"}
    df_resampled = df_full["Close"].resample(freq_map[freq]).first().dropna()

    total_invested, total_shares = 0, 0
    port_values, dates = [], []

    for date, price in df_resampled.items():
        shares         = amount / price
        total_shares  += shares
        total_invested += amount
        pval           = total_shares * df_full["Close"].asof(date)
        port_values.append(pval)
        dates.append(date)

    current_price      = df_full["Close"].iloc[-1]
    final_value        = total_shares * current_price
    profit             = final_value - total_invested
    profit_pct         = profit / total_invested * 100
    avg_cost           = total_invested / total_shares if total_shares > 0 else 0

    ls_shares      = lump_sum / df_full["Close"].iloc[0] if lump_sum > 0 else 0
    ls_final       = ls_shares * current_price
    ls_profit      = ls_final - lump_sum
    ls_pct         = ls_profit / lump_sum * 100 if lump_sum > 0 else 0

    dca_color = "green" if profit >= 0 else "red"
    ls_color  = "green" if ls_profit >= 0 else "red"

    st.markdown(f"""
    <div class="metric-row">
        <div class="metric-card">
            <div class="label">Total invested</div>
            <div class="value">{fmt_money(total_invested)}</div>
            <div class="sub">{len(dates)} {freq.lower()} deposits</div>
        </div>
        <div class="metric-card {dca_color}">
            <div class="label">Portfolio value</div>
            <div class="value">{fmt_money(final_value)}</div>
            <div class="sub">Profit: {fmt_money(profit)} ({fmt_pct(profit_pct)})</div>
        </div>
        <div class="metric-card amber">
            <div class="label">Avg cost/share</div>
            <div class="value">{fmt_money(avg_cost)}</div>
            <div class="sub">Now: {fmt_money(current_price)}</div>
        </div>
        <div class="metric-card {ls_color}">
            <div class="label">Lump sum value</div>
            <div class="value">{fmt_money(ls_final) if lump_sum > 0 else "—"}</div>
            <div class="sub">{'Profit: ' + fmt_money(ls_profit) + ' (' + fmt_pct(ls_pct) + ')' if lump_sum > 0 else 'Enter lump sum to compare'}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if avg_cost < current_price:
        st.markdown(f"""<div class="tip-box green">✅ You're in profit. Your avg cost ({fmt_money(avg_cost)}) is below today's price ({fmt_money(current_price)}).
        DCA worked — you bought more shares during every dip automatically.</div>""", unsafe_allow_html=True)
    else:
        gap = avg_cost - current_price
        st.markdown(f"""<div class="tip-box red">⏳ Currently at a loss. Avg cost ({fmt_money(avg_cost)}) is {fmt_money(gap)} above today's price.
        Keep going — continued DCA will lower your average as you buy cheaper shares each period.</div>""", unsafe_allow_html=True)

    daily_returns   = df_full["Close"].pct_change().dropna()
    avg_daily_ret   = daily_returns.mean()
    std_daily_ret   = daily_returns.std()
    trading_days_pm = 21

    proj_dates  = pd.date_range(start=df_full.index[-1], periods=projection_months * trading_days_pm, freq="B")
    proj_base   = final_value
    proj_values, proj_upper, proj_lower = [proj_base], [proj_base], [proj_base]

    for i in range(1, len(proj_dates)):
        proj_values.append(proj_values[-1] * (1 + avg_daily_ret) + amount / trading_days_pm * (freq == "Daily" or (freq == "Weekly" and i % 5 == 0) or (freq == "Monthly" and i % trading_days_pm == 0)))
        proj_upper.append(proj_upper[-1] * (1 + avg_daily_ret + std_daily_ret))
        proj_lower.append(proj_lower[-1] * (1 + avg_daily_ret - std_daily_ret))

    fig3 = go.Figure()

    fig3.add_trace(go.Scatter(x=dates, y=port_values, name="Your portfolio",
        line=dict(color="#fbbf24", width=2.5),
        hovertemplate="<b>%{x|%b %Y}</b><br>Portfolio: $%{y:,.0f}<extra></extra>"))

    invested_cum = [(i+1)*amount for i in range(len(dates))]
    fig3.add_trace(go.Scatter(x=dates, y=invested_cum, name="Amount invested",
        line=dict(color="#555", width=1.5, dash="dash"),
        hovertemplate="<b>%{x|%b %Y}</b><br>Invested: $%{y:,.0f}<extra></extra>"))

    if lump_sum > 0:
        ls_vals = [ls_shares * df_full["Close"].asof(d) for d in dates]
        fig3.add_trace(go.Scatter(x=dates, y=ls_vals, name="Lump sum",
            line=dict(color="#4ade80", width=1.5, dash="dot"),
            hovertemplate="<b>%{x|%b %Y}</b><br>Lump sum: $%{y:,.0f}<extra></extra>"))

    fig3.add_trace(go.Scatter(x=list(proj_dates)+list(proj_dates[::-1]),
        y=proj_upper+proj_lower[::-1],
        fill="toself", fillcolor="rgba(251,191,36,0.06)",
        line=dict(width=0), name="Projection range", showlegend=True))
    fig3.add_trace(go.Scatter(x=proj_dates, y=proj_values, name=f"Projection ({projection_months}mo)",
        line=dict(color="#fbbf24", width=1.5, dash="dot"),
        hovertemplate="<b>%{x|%b %Y}</b><br>Projected: $%{y:,.0f}<extra></extra>"))

    fig3.add_vline(x=df_full.index[-1], line_dash="dot", line_color="#333",
        annotation_text="Today", annotation_font_color="#555", annotation_font_size=10)

    fig3.update_layout(
        plot_bgcolor="#111", paper_bgcolor="#111",
        margin=dict(l=0, r=0, t=10, b=0), height=400,
        xaxis=dict(showgrid=False, tickfont=dict(family="DM Mono", size=10, color="#555")),
        yaxis=dict(showgrid=True, gridcolor="#1e1e1e", tickprefix="$",
                   tickfont=dict(family="DM Mono", size=10, color="#555"), autorange=True),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="#1a1a1a", font_color="#e8e8e0", bordercolor="#333"),
        legend=dict(font=dict(family="Sora", size=11, color="#999"), orientation="h", y=-0.15, bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig3, use_container_width=True)
    st.caption(f"Shaded area = projection range based on {ticker}'s own historical volatility. Not a prediction — just context.")

    st.markdown("<div class='section-title'>recent breakdown</div>", unsafe_allow_html=True)

    rows = []
    r_shares, r_invested = 0, 0
    for date, price in df_resampled.items():
        shares      = amount / price
        r_shares   += shares
        r_invested += amount
        curr_val    = r_shares * df_full["Close"].asof(date)
        pnl         = curr_val - r_invested
        rows.append({
            "Period":          date.strftime("%d %b %Y"),
            "Price paid":      f"${price:.2f}",
            "Shares bought":   f"{shares:.4f}",
            "Total shares":    f"{r_shares:.4f}",
            "Portfolio value": f"${curr_val:,.0f}",
            "P&L":             f"${pnl:+,.0f}",
            "_pnl_raw":        pnl,
        })

    df_table = pd.DataFrame(rows).tail(10)
    display_df = df_table.drop(columns=["_pnl_raw"])
    st.dataframe(
        display_df.style.apply(
            lambda col: ["color: #4ade80" if float(v.replace("$","").replace(",","").replace("+","")) >= 0
                         else "color: #f87171" for v in col]
            if col.name == "P&L" else [""] * len(col),
            axis=0
        ),
        use_container_width=True,
        hide_index=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — News Feed
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📰 News Feed":
    st.markdown(f"<div class='section-title'>latest news — {ticker}</div>", unsafe_allow_html=True)
    st.markdown(f"<p style='color:#555;font-size:0.83rem;margin-bottom:1rem'>Pulling recent headlines for {ticker} from Yahoo Finance. Click any headline to read the full article.</p>", unsafe_allow_html=True)

    news = get_news(ticker)

    if not news:
        st.warning("No news found for this ticker right now. Try again shortly.")
    else:
        for item in news:
            title     = item.get("content", {}).get("title", item.get("title", "No title"))
            url       = item.get("content", {}).get("canonicalUrl", {}).get("url", item.get("link", "#"))
            source    = item.get("content", {}).get("provider", {}).get("displayName", item.get("publisher", "Unknown"))
            pub_ts    = item.get("content", {}).get("pubDate", "")
            try:
                pub_date = datetime.strptime(pub_ts[:10], "%Y-%m-%d").strftime("%d %b %Y") if pub_ts else "Recent"
            except:
                pub_date = "Recent"

            st.markdown(f"""
            <a href="{url}" target="_blank" style="text-decoration:none">
                <div class="news-item">
                    <div class="news-title">{title}</div>
                    <div class="news-meta"><span class="news-source">{source}</span> · {pub_date}</div>
                </div>
            </a>
            """, unsafe_allow_html=True)

    st.divider()

    st.markdown("<div class='section-title'>scan all your watchlist tickers</div>", unsafe_allow_html=True)
    watchlist = st.multiselect("Select tickers to scan", list(ALL_TICKERS.values()), default=["VOO", "QQQM", "SMH"])

    if st.button("Scan news for selected tickers"):
        for t in watchlist:
            items = get_news(t)
            if items:
                st.markdown(f"<div class='section-title'>{t}</div>", unsafe_allow_html=True)
                for item in items[:3]:
                    title  = item.get("content", {}).get("title", item.get("title", "No title"))
                    url    = item.get("content", {}).get("canonicalUrl", {}).get("url", item.get("link", "#"))
                    source = item.get("content", {}).get("provider", {}).get("displayName", item.get("publisher", "Unknown"))
                    st.markdown(f"""
                    <a href="{url}" target="_blank" style="text-decoration:none">
                        <div class="news-item">
                            <div class="news-title">{title}</div>
                            <div class="news-meta"><span class="news-source">{source}</span></div>
                        </div>
                    </a>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — ETF Explained
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📚 ETF Explained":
    st.markdown("<div class='section-title'>etf 101 — the beginner guide</div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="explainer"><h4>🤔 What even is an ETF?</h4>
    <p>ETF = Exchange-Traded Fund. Think of it like a basket. Instead of buying one company's stock,
    you buy a tiny piece of hundreds or thousands of companies at once — in one purchase.
    When the basket grows, so does your money.</p></div>

    <div class="explainer"><h4>🗂️ VOO / VTI / SCHB — Broad Market ETFs</h4>
    <p>These track the whole US stock market or the S&P 500's top 500 companies.
    Apple, Microsoft, Amazon, Google — all in one. When people say "the market went up",
    they usually mean this. Low fees (0.03%), great for long-term holding. The boring choice that wins.</p></div>

    <div class="explainer"><h4>💻 QQQM / SMH / SOXX — Tech & Semiconductor ETFs</h4>
    <p>Heavy tech exposure. QQQM tracks the Nasdaq-100. SMH and SOXX are pure semiconductor plays —
    Nvidia, TSMC, AMD, Intel, ASML. Higher risk, higher reward. When AI booms, these fly.
    When rate hikes hit, these fall harder than broad market ETFs.</p></div>

    <div class="explainer"><h4>⚡ GEV / CEG / BE — Energy & Industrial</h4>
    <p>These are individual stocks or niche plays in the energy transition space.
    GE Vernova (power grids), Constellation Energy (nuclear), Bloom Energy (fuel cells).
    More volatile than ETFs — single company risk. Higher potential upside too.</p></div>

    <div class="explainer"><h4>💰 SCHD / ZEM — Dividend & Emerging Markets</h4>
    <p>SCHD pays you dividends every quarter — passive income from holding.
    ZEM gives exposure to emerging markets (China, India, Brazil, etc.) — higher growth potential
    but more geopolitical risk. Good diversification away from pure US exposure.</p></div>

    <div class="explainer"><h4>🚨 Should I panic sell during a dip?</h4>
    <p>Almost never. Selling locks in your loss permanently. Every major ETF that has ever dropped
    has recovered — the question is just when. The only valid reason to sell is if you genuinely
    need the cash for life expenses. Otherwise: hold, or better yet, buy more.</p></div>

    <div class="explainer"><h4>⏳ Time horizon matters everything</h4>
    <p>S&P 500 ETFs: hold 10+ years. In every 10-year window in history, the S&P 500 has always
    ended higher than it started — even through 2008 and COVID. Semiconductors (SMH/SOXX):
    more cyclical, can take longer to recover. Individual stocks: no guarantee of recovery.</p></div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='section-title'>etf comparison table</div>", unsafe_allow_html=True)
    st.dataframe(pd.DataFrame({
        "Ticker":     ["VOO","VTI","SCHB","QQQM","SMH","SOXX","SCHD","ZEM","GEV","CEG","AMD","AMZN"],
        "Type":       ["ETF","ETF","ETF","ETF","ETF","ETF","ETF","ETF","Stock","Stock","Stock","Stock"],
        "Tracks":     ["S&P 500","Total US","Broad US","Nasdaq-100","Semiconductors","Semiconductors","Dividend","Emerging Markets","Power grids","Nuclear energy","Chip designer","E-commerce/Cloud"],
        "Expense":    ["0.03%","0.03%","0.03%","0.15%","0.35%","0.35%","0.06%","0.11%","N/A","N/A","N/A","N/A"],
        "Risk":       ["Medium","Medium","Medium","Med-High","High","High","Med-Low","High","Very High","High","Very High","High"],
        "Best for":   ["Core holding","Core holding","Core holding","Tech growth","AI/Chip boom","AI/Chip boom","Passive income","Global diversify","Energy transition","Clean energy","Chip exposure","Tech giant"],
    }), use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — Telegram Alerts
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔔 Telegram Alerts":
    st.markdown("<div class='section-title'>telegram alert setup</div>", unsafe_allow_html=True)

    st.markdown("""<div class="explainer"><h4>How to set up your Telegram bot (5 mins)</h4>
    <p>1. Open Telegram → search <b>@BotFather</b> → send /newbot<br>
    2. Give your bot a name and username<br>
    3. Copy the token BotFather gives you (looks like: 7284920183:AAFkzPq...)<br>
    4. Start a chat with your new bot, send it any message<br>
    5. Visit: https://api.telegram.org/botYOUR_TOKEN/getUpdates in your browser<br>
    6. Find your chat ID in the JSON response under "chat": {"id": ...}<br>
    7. Paste both below and test!</p></div>""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        tg_token   = st.text_input("Telegram Bot Token", type="password", placeholder="7284920183:AAFkzPq...")
    with col2:
        tg_chat_id = st.text_input("Your Chat ID", placeholder="123456789")

    st.markdown("<div class='section-title'>alert settings</div>", unsafe_allow_html=True)

    col3, col4 = st.columns(2)
    with col3:
        alert_tickers  = st.multiselect("Watch these tickers", list(ALL_TICKERS.values()), default=["VOO", "QQQM"])
        drop_threshold = st.slider("Alert when drop from high exceeds (%)", min_value=3, max_value=30, value=10)
    with col4:
        include_news    = st.checkbox("Include latest headline in alert", value=True)
        include_dca_tip = st.checkbox("Include DCA reminder in alert", value=True)

    st.divider()

    if st.button("🧪 Send test alert"):
        if not tg_token or not tg_chat_id:
            st.error("Enter your bot token and chat ID first.")
        else:
            msg = f"""🧭 *ETF Compass — Test Alert*

✅ Your Telegram alerts are working\!

You'll get notified when any of your watched tickers drops more than {drop_threshold}% from its recent high\.

_Not financial advice\. Stay calm and DCA on\._"""
            ok = send_telegram(tg_token, tg_chat_id, msg)
            if ok:
                st.success("✅ Test message sent! Check your Telegram.")
            else:
                st.error("❌ Failed. Double-check your token and chat ID.")

    st.divider()

    if st.button("📊 Check all tickers now & alert if needed"):
        if not tg_token or not tg_chat_id:
            st.error("Enter your bot token and chat ID first.")
        else:
            alerts_sent = 0
            for t in alert_tickers:
                with st.spinner(f"Checking {t}..."):
                    try:
                        df_t = yf.Ticker(t).history(period="3mo")
                        if df_t.empty:
                            continue
                        cp    = df_t["Close"].iloc[-1]
                        high  = df_t["Close"].max()
                        fh    = (cp - high) / high * 100

                        if fh <= -drop_threshold:
                            news_line = ""
                            if include_news:
                                news_items = get_news(t)
                                if news_items:
                                    latest = news_items[0].get("content", {}).get("title", news_items[0].get("title",""))
                                    news_line = f"\n📰 Latest: _{latest}_"

                            dca_line = f"\n\n💡 _This could be a DCA opportunity\. You buy more shares at a lower price\._" if include_dca_tip else ""

                            msg = f"""🚨 *ETF Alert — {t}*

📉 Down *{abs(fh):.1f}%* from recent high
💰 Current price: *${cp:.2f}*
📊 Recent high: *${high:.2f}*{news_line}{dca_line}"""
                            send_telegram(tg_token, tg_chat_id, msg)
                            alerts_sent += 1
                            st.markdown(f"<div class='tip-box red'>🚨 Alert sent for {t} — down {fmt_pct(fh)} from high</div>", unsafe_allow_html=True)
                        else:
                            st.markdown(f"<div class='tip-box green'>✅ {t} is fine — only {fmt_pct(fh)} from high</div>", unsafe_allow_html=True)
                    except Exception as e:
                        st.warning(f"Could not check {t}: {e}")

            if alerts_sent == 0:
                st.success("All clear — no tickers triggered your threshold. No alerts sent.")
            else:
                st.success(f"{alerts_sent} alert(s) sent to Telegram!")

    st.divider()
    st.markdown("""<div class="explainer"><h4>💡 For automatic daily alerts</h4>
    <p>Right now alerts fire when you click the button. For fully automatic daily alerts
    (without opening the app), you'd need a small free server. Options:<br><br>
    • <b>Railway.app</b> — free tier, run a Python script on a schedule<br>
    • <b>GitHub Actions</b> — free, runs on a cron schedule<br>
    • <b>PythonAnywhere</b> — free tier has a daily task scheduler<br><br>
    Want me to set that up next?</p></div>""", unsafe_allow_html=True)