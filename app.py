import os
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from company_info import company_profile

st.set_page_config(page_title="Equity Research AI", layout="wide")

api_key = st.sidebar.text_input(
    "Gemini API key", type="password", value=os.environ.get("GEMINI_API_KEY", "")
)
st.title("Equity Research AI")


@st.cache_data(ttl=86400, show_spinner=False)
def get_profile(ticker, _info, api_key):
    return company_profile(_info, api_key)

@st.cache_data
def load_companies():
    """Return {'Company Name (SYMBOL)': 'SYMBOL'} sorted A-Z."""
    if os.path.exists("nifty500.csv"):
        df = pd.read_csv("nifty500.csv")
        pairs = zip(df["Company Name"], df["Symbol"])
        return dict(sorted({f"{n} ({s})": s for n, s in pairs}.items()))
    # fallback starter list if the CSV isn't there
    starter = {
        "Tata Consultancy Services": "TCS", "Infosys": "INFY", "Reliance Industries": "RELIANCE",
        "HDFC Bank": "HDFCBANK", "ICICI Bank": "ICICIBANK", "State Bank of India": "SBIN",
        "Bharti Airtel": "BHARTIARTL", "ITC": "ITC", "Larsen & Toubro": "LT",
        "Hindustan Unilever": "HINDUNILVR", "Kotak Mahindra Bank": "KOTAKBANK",
        "Axis Bank": "AXISBANK", "Wipro": "WIPRO", "HCL Technologies": "HCLTECH",
        "Tata Steel": "TATASTEEL", "Maruti Suzuki": "MARUTI", "Sun Pharma": "SUNPHARMA",
        "Bajaj Finance": "BAJFINANCE", "Asian Paints": "ASIANPAINT", "Titan": "TITAN",
        "Tech Mahindra": "TECHM", "NTPC": "NTPC", "ONGC": "ONGC",
    }
    return dict(sorted({f"{n} ({s})": s for n, s in starter.items()}.items()))


companies = load_companies()
labels = list(companies.keys())
default = next((i for i, l in enumerate(labels) if l.endswith("(TCS)")), 0)
choice = st.selectbox("Search company (start typing a name or symbol)", labels, index=default)
ticker = companies[choice]


# ---------- helper functions ----------
def fmt_cr(value):
    """Show a rupee amount in crore (1 crore = 10,000,000)."""
    return "N/A" if value is None else f"₹{value / 1e7:,.0f} Cr"


def pct(value):
    """Turn 0.253 into '25.3%'."""
    return "N/A" if value is None else f"{value * 100:.1f}%"


def num(value, digits=1):
    return "N/A" if value is None else f"{value:,.{digits}f}"


@st.cache_data(ttl=3600)  # remember results for 1 hour so the app stays fast
def load_data(ticker):
    stock = yf.Ticker(f"{ticker}.NS")
    return stock.info, stock.history(period="1y"), stock.financials


# ---------- the page ----------
if ticker:
    info, hist, fin = load_data(ticker)

    st.subheader(info.get("longName", ticker))
    st.markdown("### Company at a glance")
    location = ", ".join(x for x in [info.get("city"), info.get("country")] if x)
    st.markdown(f"- **Headquarters:** :blue[{location or 'N/A'}]")
    st.markdown(f"- **Sector:** :blue[{info.get('sector', 'N/A')}] · "
                f"**Industry:** :blue[{info.get('industry', 'N/A')}]")
    if info.get("fullTimeEmployees"):
        st.markdown(f"- **Employees:** :blue[{info['fullTimeEmployees']:,}]")

    if api_key:
        try:
            p = get_profile(ticker, info, api_key)
            st.markdown(f"- **Founded:** :blue[{p.get('founded', 'Not available')}]")
            st.markdown(f"- **Listed:** :blue[{p.get('listed', 'Not available')}]")
            st.markdown("- **Operates in:** " +
                        (", ".join(f":blue[{c}]" for c in p.get("operates_in", [])) or "Not available"))
            st.markdown("- **Domains:** " +
                        (", ".join(f":blue[{d}]" for d in p.get("domains", [])) or "Not available"))
            st.caption("Founded, listing, countries and domains are AI-generated. Verify before relying on them.")
        except Exception as e:
            st.caption(f"Could not generate the profile: {e}")
    else:
        st.caption("Add your API key in the sidebar to see founding year, listing, countries and domains.")

    # Key numbers
    st.markdown("### Key numbers")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Market cap", fmt_cr(info.get("marketCap")))
    c2.metric("P/E (trailing)", num(info.get("trailingPE")))
    c3.metric("ROE", pct(info.get("returnOnEquity")))
    c4.metric("Profit margin", pct(info.get("profitMargins")))
    c5.metric("Debt / Equity", num(info.get("debtToEquity")))

    # Share price chart
    st.markdown("### Share price (last 1 year)")
    if not hist.empty:
        fig = px.line(hist, x=hist.index, y="Close")
        fig.update_layout(yaxis_title="Price (₹)", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No price data found for this ticker.")

    # Revenue and profit chart
    st.markdown("### Revenue and net profit (annual, ₹ crore)")
    rows = {}
    for label in ["Total Revenue", "Net Income"]:
        if fin is not None and label in fin.index:
            rows[label] = fin.loc[label]

    if rows:
        df = pd.DataFrame(rows).sort_index() / 1e7
        years = [str(d.year) for d in df.index]
        fig2 = go.Figure()
        for col in df.columns:
            fig2.add_bar(x=years, y=df[col], name=col)
        fig2.update_layout(barmode="group", yaxis_title="₹ crore")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.warning("No annual financials found for this ticker.")

    st.caption("Data from Yahoo Finance via yfinance (unofficial, can have gaps). "
               "Cross-check important numbers against company filings.")