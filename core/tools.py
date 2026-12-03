"""Data tools the AI advisor can call to look up real numbers in the store dataset.

Each tool takes simple JSON arguments, queries the cleaned dataframe from core.data.load_data()
and returns a short text table. TOOLS is the OpenAI function-calling schema; run_tool() dispatches.
"""
import json
import re

import pandas as pd

from core.data import load_data

MAX_ROWS = 25


def _df():
    return load_data()


def _period(df, start=None, end=None):
    """Filter by optional ISO dates (inclusive). Defaults to the whole dataset."""
    if start:
        df = df[df.Date >= pd.Timestamp(start)]
    if end:
        df = df[df.Date <= pd.Timestamp(end)]
    return df


def _match(df, query):
    """Rows whose product name contains `query` (case- and space-insensitive) or whose StockCode equals it."""
    q = re.sub(r"\s+", "", str(query)).lower()
    names = df.Description.str.replace(" ", "", regex=False).str.lower()
    return df[names.str.contains(q, na=False, regex=False) | (df.StockCode.str.lower() == q)]


def _money(x):
    return f"Rs {x:,.0f}"


def _table(t: pd.DataFrame) -> str:
    if t.empty:
        return "No matching data."
    return t.head(MAX_ROWS).to_string()


def store_overview() -> str:
    """Store-wide summary, always included in the advisor's context."""
    df = _df()
    monthly = df.groupby(pd.Grouper(key="Date", freq="MS")).agg(
        Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"), Customers=("CustomerID", "nunique"))
    monthly.index = monthly.index.strftime("%b %Y")
    monthly["Revenue"] = monthly.Revenue.map(_money)
    top = (df.groupby("Description").agg(Revenue=("Revenue", "sum"), Units=("Quantity", "sum"))
           .nlargest(10, "Revenue"))
    top["Revenue"] = top.Revenue.map(_money)
    countries = df.groupby("Country").Revenue.sum().nlargest(5).map(_money)
    return (f"Data covers {df.Date.min():%d %b %Y} to {df.Date.max():%d %b %Y} (latest day in the data = 'today'). "
            f"Currency: Pakistani rupees (Rs).\n"
            f"Totals: revenue {_money(df.Revenue.sum())}, {df.InvoiceNo.nunique():,} orders, "
            f"{df.CustomerID.nunique():,} known customers, {df.StockCode.nunique():,} products, "
            f"{df.Country.nunique()} countries.\n"
            f"Monthly:\n{monthly.to_string()}\n"
            f"Top 10 products by revenue (all time):\n{top.to_string()}\n"
            f"Top countries by revenue:\n{countries.to_string()}")


# ── tools ────────────────────────────────────────────────────────────────
def top_products(start=None, end=None, n=10, by="revenue", country=None, ascending=False):
    df = _period(_df(), start, end)
    if country:
        df = df[df.Country.str.lower() == country.lower()]
    t = df.groupby(["StockCode", "Description"]).agg(
        revenue=("Revenue", "sum"), units=("Quantity", "sum"), orders=("InvoiceNo", "nunique"))
    col = by if by in t.columns else "revenue"
    t = t.sort_values(col, ascending=ascending).head(min(int(n), MAX_ROWS))
    t["revenue"] = t.revenue.round(2)
    return _table(t.reset_index(level=0))


def product_sales(query, start=None, end=None, freq=None):
    df = _period(_df(), start, end)
    m = _match(df, query)
    if m.empty:
        return f"No product matches '{query}'. Try a shorter word."
    out = m.groupby(["StockCode", "Description"]).agg(
        revenue=("Revenue", "sum"), units=("Quantity", "sum"), orders=("InvoiceNo", "nunique"),
        customers=("CustomerID", "nunique"), avg_price=("UnitPrice", "mean"),
        first_sold=("Date", "min"), last_sold=("Date", "max")).sort_values("revenue", ascending=False).round({"revenue": 2, "avg_price": 2})
    text = f"{len(out)} matching product(s):\n{_table(out)}"
    if freq in ("D", "W", "M"):
        s = m.groupby(pd.Grouper(key="Date", freq={"D": "D", "W": "W-MON", "M": "MS"}[freq])).agg(
            revenue=("Revenue", "sum"), units=("Quantity", "sum")).round(2)
        text += f"\nOver time (all matches combined, last {MAX_ROWS} periods):\n{s.tail(MAX_ROWS).to_string()}"
    return text


def sales_summary(start=None, end=None, freq="M", country=None):
    df = _period(_df(), start, end)
    if country:
        df = df[df.Country.str.lower() == country.lower()]
    if df.empty:
        return "No sales in that period."
    rule = {"D": "D", "W": "W-MON", "M": "MS"}.get(freq, "MS")
    s = df.groupby(pd.Grouper(key="Date", freq=rule)).agg(
        revenue=("Revenue", "sum"), orders=("InvoiceNo", "nunique"),
        customers=("CustomerID", "nunique"), units=("Quantity", "sum")).round(2)
    s = s[s.orders > 0]
    head = (f"{df.Date.min():%d %b %Y} to {df.Date.max():%d %b %Y}: revenue {_money(df.Revenue.sum())}, "
            f"{df.InvoiceNo.nunique():,} orders, {df.CustomerID.nunique():,} customers, "
            f"avg order {_money(df.Revenue.sum() / df.InvoiceNo.nunique())}.")
    return f"{head}\nBy period (last {MAX_ROWS}):\n{s.tail(MAX_ROWS).to_string()}"


def weekday_pattern(start=None, end=None):
    df = _period(_df(), start, end)
    daily = df.groupby("Date").Revenue.sum()
    t = daily.groupby(daily.index.day_name()).agg(avg_revenue="mean", days="count").round(0)
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return _table(t.reindex([d for d in order if d in t.index]))


def country_breakdown(start=None, end=None, n=10):
    df = _period(_df(), start, end)
    t = df.groupby("Country").agg(revenue=("Revenue", "sum"), orders=("InvoiceNo", "nunique"),
                                  customers=("CustomerID", "nunique")).sort_values("revenue", ascending=False)
    t["share"] = (t.revenue / t.revenue.sum()).map("{:.1%}".format)
    return _table(t.round(2).head(min(int(n), MAX_ROWS)))


def top_customers(start=None, end=None, n=10, country=None):
    df = _period(_df().dropna(subset=["CustomerID"]), start, end)
    if country:
        df = df[df.Country.str.lower() == country.lower()]
    t = df.groupby("CustomerID").agg(revenue=("Revenue", "sum"), orders=("InvoiceNo", "nunique"),
                                     last_order=("Date", "max"), country=("Country", "first"))
    t.index = t.index.astype(int)
    return _table(t.round({"revenue": 2}).nlargest(min(int(n), MAX_ROWS), "revenue"))


def customer_lookup(customer_id):
    df = _df()
    try:
        cid = float(customer_id)
    except (TypeError, ValueError):
        return "Customer IDs are numbers, e.g. 12346."
    c = df[df.CustomerID == cid]
    if c.empty:
        return f"No customer with ID {customer_id}."
    end = df.Date.max()
    fav = c.groupby("Description").agg(units=("Quantity", "sum"), revenue=("Revenue", "sum")).nlargest(8, "revenue").round(2)
    orders = c.groupby("InvoiceNo").agg(date=("Date", "first"), total=("Revenue", "sum")).sort_values("date").tail(8).round(2)
    return (f"Customer {int(cid)} ({c.Country.iloc[0]}): total spend {_money(c.Revenue.sum())}, "
            f"{c.InvoiceNo.nunique()} orders, first {c.Date.min():%d %b %Y}, last {c.Date.max():%d %b %Y} "
            f"({(end - c.Date.max()).days} days before the last day in the data).\n"
            f"Favourite products:\n{fav.to_string()}\nRecent orders:\n{orders.to_string()}")


def bought_together(query, n=10):
    df = _df()
    hit = _match(df, query)
    if hit.empty:
        return f"No product matches '{query}'."
    invoices = hit.InvoiceNo.unique()
    other = df[df.InvoiceNo.isin(invoices) & ~df.Description.isin(hit.Description.unique())]
    t = other.groupby("Description").InvoiceNo.nunique().nlargest(min(int(n), MAX_ROWS)).rename("shared_orders").to_frame()
    t["pct_of_orders"] = (t.shared_orders / len(invoices)).map("{:.0%}".format)
    return f"{len(invoices)} orders contain '{query}'. Most often bought with it:\n{_table(t)}"


_DATE = {"type": "string", "description": "ISO date YYYY-MM-DD (optional)"}
_N = {"type": "integer", "description": "How many rows (max 25)"}
_COUNTRY = {"type": "string", "description": "Optional country name, e.g. 'United Kingdom'"}


def _fn(name, desc, props, required=()):
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": props, "required": list(required)}}}


TOOLS = [
    _fn("top_products", "Best (or worst, ascending=true) selling products in a date range.",
        {"start": _DATE, "end": _DATE, "n": _N, "country": _COUNTRY, "ascending": {"type": "boolean"},
         "by": {"type": "string", "enum": ["revenue", "units", "orders"]}}),
    _fn("product_sales", "Sales of products whose name contains a word (or a StockCode), optionally over time.",
        {"query": {"type": "string"}, "start": _DATE, "end": _DATE,
         "freq": {"type": "string", "enum": ["D", "W", "M"], "description": "Add a daily/weekly/monthly trend"}},
        ["query"]),
    _fn("sales_summary", "Revenue, orders, customers and units for a date range, split by day/week/month.",
        {"start": _DATE, "end": _DATE, "country": _COUNTRY, "freq": {"type": "string", "enum": ["D", "W", "M"]}}),
    _fn("weekday_pattern", "Average revenue per weekday, to find busy and quiet days.",
        {"start": _DATE, "end": _DATE}),
    _fn("country_breakdown", "Revenue, orders and customers per country.", {"start": _DATE, "end": _DATE, "n": _N}),
    _fn("top_customers", "Biggest-spending customers in a date range.",
        {"start": _DATE, "end": _DATE, "n": _N, "country": _COUNTRY}),
    _fn("customer_lookup", "Profile of one customer: spend, orders, favourite products, recency.",
        {"customer_id": {"type": "string"}}, ["customer_id"]),
    _fn("bought_together", "Products most often in the same order as a given product (for bundles).",
        {"query": {"type": "string"}, "n": _N}, ["query"]),
]

_FUNCS = {f.__name__: f for f in (top_products, product_sales, sales_summary, weekday_pattern,
                                  country_breakdown, top_customers, customer_lookup, bought_together)}


def run_tool(name: str, arguments: str) -> str:
    try:
        args = json.loads(arguments or "{}")
        return _FUNCS[name](**args)
    except Exception as e:  # report errors back to the model instead of crashing the page
        return f"Tool error ({name}): {e}"
