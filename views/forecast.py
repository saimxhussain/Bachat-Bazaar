from html import escape

import plotly.graph_objects as go
import streamlit as st

from core import models as M
from core import theme, ui
from core.buying import buy_plan
from core.data import load_data
from core.llm import chat_panel
from core.theme import icon
from core.trends import online_trends

df = load_data()
names = M.product_names(df)
theme.header("forecast", "Sales Forecast",
             "What to buy and how much, from your own sales and what is selling online in Pakistan right now.")

c = st.columns(2)
days = c[0].select_slider("Plan stock for the next", [7, 14, 21, 30], 14, format_func=lambda d: f"{d} days")
cost_share = c[1].select_slider("Your buying cost", [0.40, 0.50, 0.55, 0.60, 0.70], 0.55,
                                format_func=lambda v: f"{v:.0%} of selling price",
                                help="Used to estimate how much money the order needs.")

# ── online trends (cached for a day) ─────────────────────────────────────
top_names = df.groupby("Description").Revenue.sum().nlargest(12).index
hint = ", ".join(top_names) + " (home decor, gifts, party supplies, kitchen and lunch bags)"
tr = online_trends(hint)
trends = tr["products"]

own, new = buy_plan(df, days, trends, cost_share, st.session_state.get("stock_upload"))
r = M.sales_forecast(df, days)
f = r["forecast"]

m = st.columns(3)
m[0].metric(f"Expected sales, next {days} days", ui.money(f.sum()))
m[1].metric("Items to order", f"{len(own) + len(new)}")
m[2].metric("Money needed", ui.money(own.cost.sum() + new.cost.sum()),
            help=f"Order quantity × selling price × {cost_share:.0%} buying cost.")


def _row(name, why, meta, qty, cost, badge, badge_cls, ic, link=""):
    src = (f'<a class="src" href="{escape(link, quote=True)}" target="_blank" rel="noopener noreferrer">See it online</a>'
           if link else "")
    return (f'<div class="bz-buy"><span class="pi">{icon(ic)}</span>'
            f'<div class="tx"><span class="bd {badge_cls}">{escape(badge)}</span><b>{escape(name)}</b>'
            f'<span class="why">{escape(why)}</span><span class="meta">{meta}</span>{src}</div>'
            f'<div class="q"><small>Buy</small><strong>{qty:,}</strong><span>{escape(ui.money(cost))}</span></div></div>')


# ── your products to reorder ─────────────────────────────────────────────
with st.container(key="card-buy"):
    st.html(ui.card_head("Your buy list", f"Best sellers to reorder so you don't run out in the next {days} days. "
                         "Quantities are rounded up to packs of 6.", "cart"))
    if own.empty:
        st.html('<p class="bz-note">Your stock covers the next weeks. Nothing to reorder right now.</p>')
    else:
        badge = {"Stock-out risk": ("Running out", "out"), "Reorder now": ("Reorder now", "low")}
        rows = ""
        for code, p in own.iterrows():
            b, cls = ("Trending online", "hot") if isinstance(p.trend, str) else badge.get(p.status, ("Keep stocked", "ok"))
            meta = (f"Rs {p.price:,.0f} each &nbsp;|&nbsp; sells about {p.per_week:,.0f} a week &nbsp;|&nbsp; "
                    f"{p.on_hand:,.0f} in stock")
            rows += _row(p["product"], p.why, meta, int(p.qty), p.cost, b, cls, "box")
        st.html(f'<div class="bz-buylist">{rows}</div>')
    st.caption("Stock levels are simulated until you upload yours on the Stock Alerts page."
               if "stock_upload" not in st.session_state else "Using the stock file you uploaded on Stock Alerts.")

# ── new items trending online ────────────────────────────────────────────
with st.container(key="card-trend"):
    st.html(ui.card_head("Trending online in Pakistan", "Popular products you don't sell yet. "
                         "Order a small trial batch first; these quantities are estimates.", "sparkle"))
    if tr["error"]:
        st.info(tr["error"], icon=":material/info:")
    elif new.empty:
        st.html('<p class="bz-note">Everything trending online is already on your buy list above.</p>')
    else:
        rows = ""
        for _, p in new.iterrows():
            meta = f"Rs {p.price_low:,.0f} to Rs {p.price_high:,.0f} online" + (f" &nbsp;|&nbsp; {escape(p.category)}" if p.category else "")
            rows += _row(p["product"], p.why, meta, int(p.qty), p.cost, "New: try it", "new", "sparkle", p.source)
        st.html(f'<div class="bz-buylist">{rows}</div>')
    a, b = st.columns([3, 1.3], vertical_alignment="center")
    a.caption(f"Checked online at {tr['checked'].astimezone(ui.pk_tz()):%d %b, %H:%M} (Pakistan time). "
              "Updates once a day. Prices are from Pakistani websites.")
    if b.button("Check again", icon=":material/refresh:", key="trend_refresh"):
        online_trends.clear()
        st.rerun()

# ── the forecast itself, on request ──────────────────────────────────────
with st.expander("Show the sales forecast graph"):
    k = st.columns(2)
    k[0].metric("Test error (WAPE)", f"{r['wape']:.1%}", help="Error on the last 28 days, which the model never saw")
    k[1].metric("Beats naive baseline by", f"{1 - r['mae'] / r['mae_naive']:.0%}", help="Naive = same weekday last week")
    h = r["history"].iloc[-90:]
    fig = go.Figure()
    fig.add_scatter(x=h.index, y=h.values, name="Actual", line=dict(color="#8CA6A3"))
    fig.add_scatter(x=r["backtest"].index, y=r["backtest"].predicted, name="Backtest (unseen)", line=dict(dash="dot"))
    fig.add_scatter(x=f.index, y=f.values, name="Forecast", line=dict(width=3))
    fig.update_layout(title="Daily sales (Rs)", legend=dict(orientation="h", y=-0.2), margin=dict(l=50, r=10, t=50, b=40))
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    open_days = f[f > 0.25 * f.median()]
    st.write(f"**Busiest day:** {f.idxmax():%a %d %b} ({ui.money(f.max())}). "
             f"**Quietest open day:** {open_days.idxmin():%a %d %b} ({ui.money(open_days.min())}).")
    st.caption("Gradient Boosting on calendar features, recent sales and 7/28-day averages, one day at a time.")

ctx = (f"Sales forecast next {days} days: {ui.money(f.sum())}. Buying cost {cost_share:.0%} of selling price.\n"
       "Buy list (your products):\n"
       + own[["product", "status", "per_week", "on_hand", "qty", "price", "cost"]].round(0).to_string(index=False)
       + "\nNew items trending online in Pakistan (trial orders):\n"
       + (new[["product", "price_low", "price_high", "qty", "cost", "why"]].round(0).to_string(index=False) if len(new)
          else (tr["error"] or "none")))
chat_panel(ctx)
