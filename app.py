import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Equity Research AI", layout="wide")
st.title("Equity Research AI")

ticker = st.text_input("NSE ticker (e.g. TCS, RELIANCE, INFY)", "TCS").upper()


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
    with st.expander("Business description"):
        st.write(info.get("longBusinessSummary", "No description available."))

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