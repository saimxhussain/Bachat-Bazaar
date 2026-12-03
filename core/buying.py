"""The buy list: what to order and how much, from your own sales plus what is trending online.

- Your best sellers: forecast demand for the planning period (12-week trend per product), minus stock
  on hand, plus safety stock (same model as Stock Alerts). Items that are also trending online get +20%.
- Trending online items you don't sell yet: a small trial order, sized like your own products in the
  same price band. These are guesses, marked as such.
Costs use your buying cost as a share of the selling price.
"""
import numpy as np
import pandas as pd

from core import models as M

TREND_BOOST = 1.2


def _round_pack(q: float, pack: int = 6) -> int:
    """Suppliers sell in packs; round up to a multiple of 6 (at least one pack)."""
    return int(max(pack, np.ceil(q / pack) * pack))


def _keywords(text: str) -> list[str]:
    stop = {"set", "of", "and", "the", "with", "for", "a", "pack", "pcs", "piece", "pieces"}
    return [w for w in "".join(c if c.isalnum() else " " for c in text.lower()).split() if len(w) > 2 and w not in stop]


def match_trends(names: pd.Series, trends: list[dict]) -> dict:
    """StockCode -> trend name, when a trending item's keyword appears in your product name."""
    low = names.str.lower()
    hits = {}
    for t in trends:
        kws = _keywords(t["keyword"]) or _keywords(t["name"])
        if not kws:
            continue
        mask = np.logical_and.reduce([low.str.contains(k, regex=False) for k in kws])
        for code in names.index[mask]:
            hits.setdefault(code, t["name"])
    return hits


def buy_plan(df: pd.DataFrame, days: int, trends: list[dict], cost_share: float = 0.55,
             stock: pd.Series | None = None, max_rows: int = 15) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (your products to reorder, new trending items to try)."""
    names = M.product_names(df)
    dem = M.product_demand(df)
    on_hand = stock if stock is not None else M.demo_stock(dem)
    plan = M.reorder_plan(dem, on_hand, lead_days=7, cover_days=days)

    recent = df[df.Date > df.Date.max() - pd.Timedelta(days=90)]
    price = recent.groupby("StockCode").UnitPrice.median().reindex(plan.index).fillna(df.groupby("StockCode").UnitPrice.median())
    trend_of = match_trends(names.reindex(plan.index), trends)

    p = plan.assign(product=names.reindex(plan.index), price=price, trend=pd.Series(trend_of).reindex(plan.index))
    p["qty"] = p.order_qty * np.where(p.trend.notna(), TREND_BOOST, 1.0)
    p = p[p.qty > 0].copy()
    p["qty"] = p.qty.map(_round_pack)
    p["cost"] = p.qty * p.price * cost_share
    p["per_week"] = p.next_week.round()
    lasts = "Current stock lasts about " + p.days_cover.clip(lower=0).round().astype(int).astype(str) + " days"
    p["why"] = np.where(p.trend.notna(), "Your best seller, also trending online. " + lasts, lasts)
    rank = p.status.map({"Stock-out risk": 0, "Reorder now": 1}).fillna(2) - p.trend.notna() * 0.5
    own = p.assign(rank=rank).sort_values(["rank", "cost"], ascending=[True, False]).head(max_rows)

    # new items: trial order sized like your products in the same price band
    weekly_units = dem.next_week
    unit_price = price.reindex(dem.index)
    rows = []
    matched = set(trend_of.values())
    for t in trends:
        if t["name"] in matched:
            continue
        band = weekly_units[(unit_price > t["price"] * 0.5) & (unit_price < t["price"] * 1.5)]
        base = band.median() if len(band) >= 3 else weekly_units.median()
        qty = _round_pack(0.25 * base * days / 7)              # a quarter of a similar item's demand: a test, not a bet
        rows.append(dict(product=t["name"], category=t["category"], why=t["why"], price_low=t["price_low"],
                         price_high=t["price_high"], price=t["price"], qty=qty, cost=qty * t["price"] * cost_share,
                         source=t["source"]))
    new = pd.DataFrame(rows, columns=["product", "category", "why", "price_low", "price_high", "price", "qty", "cost", "source"])
    return own, new
