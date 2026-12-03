import streamlit as st

from core import theme, ui
from core.auth import require_login
from core.data import load_data

st.set_page_config(page_title="Bachat Bazaar", page_icon="🛍️", layout="wide")

require_login()          # login first; nothing below runs until success
theme.apply()
ui.topbar(load_data())

nav = st.navigation([
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/forecast.py", title="Sales Forecast", icon=":material/trending_up:"),
    st.Page("views/segments.py", title="Customer Segments", icon=":material/groups:"),
    st.Page("views/recommend.py", title="Recommendations", icon=":material/layers:"),
    st.Page("views/churn.py", title="Churn Risk", icon=":material/warning:"),
    st.Page("views/clv.py", title="Customer Value", icon=":material/diamond:"),
    st.Page("views/stock.py", title="Stock Alerts", icon=":material/inventory_2:"),
    st.Page("views/pricing.py", title="Promotions", icon=":material/sell:"),
    st.Page("views/report.py", title="Model Report", icon=":material/analytics:"),
])
st.session_state["_page_key"] = nav.title   # gives each page its own AI chat history

# First page after sign-in: cover the build-up (models, product photos) with a looping loader.
cover = st.empty()
if not st.session_state.get("_ready"):
    cover.html(ui.loader())
try:
    nav.run()
    st.session_state["_ready"] = True
finally:
    cover.empty()
