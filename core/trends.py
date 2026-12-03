"""What is selling online in Pakistan right now, with prices in rupees.

Uses GPT-4o mini through OpenRouter with live web search (the `web` plugin, about US$0.02 per lookup).
Results are cached for a day, so the page does not search the web on every visit.
"""
import json
import os
import re
from datetime import datetime, timezone

import streamlit as st
from openai import OpenAI

from core.llm import _key

MODEL = "openai/gpt-4o-mini"
PROMPT = """You are a retail buyer for a small general store in Pakistan.
The store sells things like: {hint}.
Search the web for products in these and closely related categories that are selling strongly or are heavily
searched in Pakistan right now (Daraz best sellers, Pakistani online shops, current search trends).

Return ONLY a JSON object, no other text:
{{"products": [
  {{"name": "short product name",
    "keyword": "1-2 generic words a shop would use for it, e.g. 'fairy lights'",
    "category": "e.g. Home decor",
    "price_low_pkr": 1200, "price_high_pkr": 1800,
    "why": "one short sentence on why it is selling now",
    "source": "URL of a page that shows the product or price"}}
]}}
Give 10 products. Prices are typical retail prices in Pakistani rupees on Pakistani websites.
Only include products and prices you actually found in the search results."""


def _parse(text: str) -> list[dict]:
    """Pull the product list out of the model's reply (tolerates code fences and stray text)."""
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return []
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError:
        return []
    out = []
    for p in data.get("products", []) if isinstance(data, dict) else []:
        try:
            lo, hi = float(p.get("price_low_pkr") or 0), float(p.get("price_high_pkr") or 0)
        except (TypeError, ValueError):
            continue
        if not p.get("name") or hi <= 0:
            continue
        lo, hi = (lo or hi), max(lo, hi)
        src = str(p.get("source") or "")
        out.append(dict(name=str(p["name"]).strip()[:60], keyword=str(p.get("keyword") or p["name"]).strip()[:30],
                        category=str(p.get("category") or "").strip()[:30], why=str(p.get("why") or "").strip()[:160],
                        price_low=lo, price_high=hi, price=(lo + hi) / 2,
                        source=src if src.startswith(("http://", "https://")) else ""))
    return out


def _cite_url(a) -> str:
    uc = a.get("url_citation") if isinstance(a, dict) else getattr(a, "url_citation", None)
    url = uc.get("url") if isinstance(uc, dict) else getattr(uc, "url", "")
    return url or ""


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def online_trends(hint: str) -> dict:
    """{'products': [...], 'checked': datetime, 'error': str | None}. Cached for 24 hours."""
    now = datetime.now(timezone.utc)
    key = _key()
    if not key or key.startswith("paste-"):
        return dict(products=[], checked=now, error="Add OPENROUTER_API_KEY in the app's Secrets to see online trends.")
    try:
        client = OpenAI(base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"), api_key=key)
        r = client.chat.completions.create(
            model=MODEL, temperature=0.2, max_tokens=1800,
            messages=[{"role": "user", "content": PROMPT.format(hint=hint)}],
            extra_body={"plugins": [{"id": "web", "max_results": 6}]})
        msg = r.choices[0].message
        products = _parse(msg.content)
        # fall back to the search citations for missing source links
        cites = [_cite_url(a) for a in (getattr(msg, "annotations", None) or [])]
        for p, url in zip([p for p in products if not p["source"]], [c for c in cites if c]):
            p["source"] = url
        if not products:
            return dict(products=[], checked=now, error="The web search came back without usable products. Try refreshing.")
        return dict(products=products, checked=now, error=None)
    except Exception as e:
        return dict(products=[], checked=now, error=f"Online search failed: {e}")
