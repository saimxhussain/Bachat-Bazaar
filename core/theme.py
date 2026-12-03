"""Bachat Bazaar look: deep teal panels on pale mint, light inner cards, pill buttons, Montserrat type.

Call `theme.apply()` once from app.py. Page components live in core/ui.py.
"""
from html import escape
from urllib.parse import quote

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

BRAND = "Bachat Bazaar"
TEAL, MID, AMBER, PALE, SLATE, CORAL = "#0B4F4C", "#2E9C93", "#E39B4B", "#7FC8BF", "#5B7F95", "#D9645A"
PALETTE = [TEAL, MID, AMBER, PALE, SLATE, CORAL, "#A3B86C"]
CARD = "#EEF4F3"

# (light, deep) gradient pair for the big glass page icons
TINTS = {
    "orange": ("#FFC24D", "#FF8A00"), "blue": ("#7FB2FF", "#2F6BFF"), "green": ("#5EEB9B", "#12B76A"),
    "purple": ("#C4A3FF", "#7C4DFF"), "coral": ("#FF9AA8", "#F0405E"), "cyan": ("#7DEBFA", "#0EA5C6"),
}

# Lucide-style 24px line icons (inner SVG markup only)
ICONS = {
    "arrow-up": '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
    "arrow-down": '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    "cart": '<circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>',
    "forecast": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "bag": '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "gem": '<path d="M6 3h12l4 6-10 13L2 9Z"/><path d="M11 3 8 9l4 13 4-13-3-6"/><path d="M2 9h20"/>',
    "box": '<path d="m7.5 4.27 9 5.15"/><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z"/><path d="m3.3 7 8.7 5 8.7-5"/><path d="M12 22V12"/>',
    "tag": '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"/><circle cx="7.5" cy="7.5" r="1"/>',
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "chevron": '<path d="m9 18 6-6-6-6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    "sparkle": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8L21.5 17.5l-1.8.7L19 20l-.7-1.8-1.8-.7 1.8-.7z"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 13h4"/><path d="M10 17h4"/>',
}

# page key -> (icon, tint) for the page headers
PAGES = {
    "home": ("cart", "orange"), "forecast": ("forecast", "blue"), "segments": ("users", "purple"),
    "recommend": ("bag", "coral"), "churn": ("alert", "coral"), "clv": ("gem", "cyan"),
    "stock": ("box", "green"), "pricing": ("tag", "orange"), "report": ("file", "blue"),
}

LOGO = ("data:image/svg+xml," + quote(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 36 36'>"
    "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#EEF4F3'/>"
    "<stop offset='1' stop-color='#CFE3E0'/></linearGradient></defs>"
    "<rect width='36' height='36' rx='10' fill='url(#g)'/>"
    "<path d='M13.4 14.5V12a4.6 4.6 0 0 1 9.2 0v2.5' fill='none' stroke='#0B4F4C' stroke-width='2.2' stroke-linecap='round'/>"
    "<path d='M9 14.5h18l-1.3 13.6a2 2 0 0 1-2 1.8H12.3a2 2 0 0 1-2-1.8z' fill='#0B4F4C'/>"
    "<path d='M15.6 18.6v8.6M15.6 18.6h2.9a2.1 2.1 0 0 1 0 4.2h-2.9M15.6 22.8h3.2a2.2 2.2 0 0 1 0 4.4h-3.2' "
    "fill='none' stroke='#EEF4F3' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'/>"
    "<circle cx='28.6' cy='8' r='3.3' fill='#E39B4B'/><path d='M28.6 6.4v3.2M27.2 8h2.8' stroke='white' "
    "stroke-width='1.1' stroke-linecap='round'/></svg>", safe=""))

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&family=Big+Shoulders+Display:wght@800&display=swap');

:root{color-scheme:light;
  --bg:#DCE7E6;--teal:#0B4F4C;--teal-2:#0F625E;--mid:#2E9C93;--pale:#9AD7CF;--card:#EEF4F3;--card-2:#E3ECEB;
  --ink:#0A2E2C;--muted:#4E6B69;--on-teal:#EAF3F2;--on-teal-muted:#A9C9C5;--line:#C9DAD8;
  --green:#127A4B;--green-soft:#D2EEDF;--red:#B42318;--red-soft:#FADCD9;--amber:#9A5B13;--amber-soft:#F8E6CF;
  --r-panel:30px;--r-card:24px;--r-pill:999px;
  --lift:0 14px 30px -18px rgba(6,47,45,.55);
  --inset:inset 0 2px 0 rgba(255,255,255,.85),inset 0 -6px 14px rgba(11,79,76,.06)}

/* ── base ──────────────────────────────────────────────── */
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stHeader"]{
  background:radial-gradient(1200px 700px at 85% -10%,#EEF5F4 0,transparent 60%),
             linear-gradient(160deg,#E4EEED 0,var(--bg) 55%,#D3E1E0 100%) !important;color:var(--ink) !important}
.stApp [data-testid="stMarkdownContainer"],.stApp [data-testid="stWidgetLabel"],.stApp label,
.stApp h1,.stApp h2,.stApp h3,.stApp h4{color:var(--ink)}
.stApp, .stApp :is(p,li,label,h1,h2,h3,h4,h5,h6,button,input,textarea,a,td,th,
  [data-testid="stMetricValue"],[data-testid="stMetricLabel"]){
  font-family:'Montserrat','Segoe UI',system-ui,sans-serif !important}
[data-testid="stHeader"]{background:transparent !important}
[data-testid="stToolbar"] *,[data-testid="stHeader"] button{color:var(--teal) !important}
div[data-testid="stElementContainer"]:has(> style), div[data-testid="stElementContainer"]:has(> div > style){display:none}
.block-container{max-width:1280px;padding:3.8rem 2rem 4rem}
@media (max-width:760px){.block-container{padding:3.6rem .8rem 5rem}}
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"] button{background:var(--teal) !important;border-radius:12px !important}
[data-testid="stExpandSidebarButton"] *,[data-testid="stSidebarCollapsedControl"] button *{color:var(--on-teal) !important}
h1,h2,h3{letter-spacing:-.01em;font-weight:700 !important}
h2,h3{color:var(--teal) !important}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] *{color:var(--muted) !important}
:focus-visible{outline:3px solid var(--mid) !important;outline-offset:2px}

/* ── sidebar = the teal nav bar ────────────────────────── */
[data-testid="stSidebar"],[data-testid="stSidebar"] > div{background:var(--teal) !important;border-right:none}
[data-testid="stSidebar"] *{color:var(--on-teal)}
[data-testid="stSidebarHeader"]{padding:1.5rem 1.1rem 1rem}
[data-testid="stSidebarHeader"]::before{content:"Bachat Bazaar";flex:1;font-weight:800;font-size:1.1rem;white-space:nowrap;
  color:var(--on-teal);line-height:38px;padding-left:50px;background:url("LOGO_URI") no-repeat left center/38px 38px}
[data-testid="stSidebarHeader"] button *{color:var(--on-teal) !important}
[data-testid="stSidebarNavLink"]{border-radius:var(--r-pill) !important;margin:4px 0;padding:.55rem 1rem;font-weight:600}
[data-testid="stSidebarNavLink"] *{color:var(--on-teal) !important}
[data-testid="stSidebarNavLink"]:hover{background:var(--teal-2) !important}
[data-testid="stSidebarNavLink"][aria-current="page"]{background:var(--card) !important;box-shadow:var(--inset)}
[data-testid="stSidebarNavLink"][aria-current="page"] *{color:var(--teal) !important;font-weight:700}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] *{color:var(--on-teal-muted) !important}
[data-testid="stSidebar"] .stButton > button{background:transparent;color:var(--on-teal);border:1.5px solid var(--on-teal-muted)}

/* ── light cards (charts, tables, chat, home cards) ───── */
[class*="st-key-card-"],[data-testid="stExpander"],[data-testid="stPlotlyChart"],
[data-testid="stChatMessage"],[data-testid="stAlert"]{
  background:var(--card) !important;border:none !important;border-radius:var(--r-card) !important;
  box-shadow:var(--inset),var(--lift)}
[class*="st-key-card-"]{padding:1.2rem 1.3rem 1.1rem}
[data-testid="stPlotlyChart"]{padding:.5rem .7rem;overflow:hidden}
[class*="st-key-card-"] [data-testid="stPlotlyChart"]{box-shadow:none !important;padding:0;background:transparent !important}
[data-testid="stExpander"] details{border:none !important;background:transparent !important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{color:var(--teal) !important;font-weight:600}
[data-testid="stDataFrame"]{border-radius:18px;overflow:hidden;border:1.5px solid var(--line);background:var(--card)}

/* the AI advisor card sits on teal, like the big panels in the reference */
.st-key-card-ai{background:var(--teal) !important;box-shadow:var(--lift)}
.st-key-card-ai *{color:var(--on-teal)}
.st-key-card-ai .bz-ch p{color:var(--on-teal-muted)}
.st-key-card-ai [data-testid="stChatMessage"] *{color:var(--ink)}
.st-key-card-ai [data-testid="stCaptionContainer"] *{color:var(--on-teal-muted) !important}
.st-key-card-ai hr{border-color:rgba(169,201,197,.3)}

/* ── teal metric tiles ─────────────────────────────────── */
[data-testid="stMetric"]{background:var(--teal) !important;border-radius:var(--r-card);padding:1rem 1.2rem;box-shadow:var(--lift)}
[data-testid="stMetric"] *{color:var(--on-teal) !important}
[data-testid="stMetricLabel"] *{color:var(--on-teal-muted) !important;font-weight:600}
[data-testid="stMetricValue"]{font-weight:800 !important}
[data-testid="stMetricDelta"]{background:var(--card);border-radius:var(--r-pill);padding:.05rem .6rem;width:fit-content}
[data-testid="stMetricDelta"] *{color:var(--teal) !important}

/* ── buttons: pills ────────────────────────────────────── */
.stButton > button,.stDownloadButton > button,[data-testid="stPageLink"] a{border-radius:var(--r-pill);padding:.55rem 1.4rem;
  font-weight:700;font-size:.82rem;letter-spacing:.06em;text-transform:uppercase;
  background:var(--card);color:var(--teal);border:1.5px solid var(--teal);box-shadow:var(--inset)}
.stButton > button p,.stDownloadButton > button p{font-weight:700}
.stButton > button:hover,.stDownloadButton > button:hover{background:#fff;color:var(--teal);border-color:var(--teal)}
.stButton > button[kind="primary"]{background:var(--teal);color:var(--on-teal);border:none;box-shadow:var(--lift)}
.stButton > button[kind="primary"] *{color:var(--on-teal) !important}
.stButton > button[kind="primary"]:hover{background:var(--teal-2)}
.st-key-card-ai .stButton > button[kind="primary"]{background:var(--card);color:var(--teal);box-shadow:var(--inset)}
.st-key-card-ai .stButton > button[kind="primary"] *{color:var(--teal) !important}

/* ── tabs: pills ───────────────────────────────────────── */
[data-baseweb="tab-list"],[data-testid="stTabs"] [role="tablist"]{gap:.45rem;flex-wrap:wrap}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none !important}
[data-testid="stTab"],[data-baseweb="tab"]{border-radius:var(--r-pill) !important;padding:.4rem 1.1rem !important;height:auto !important;
  background:var(--card) !important;border:1.5px solid var(--teal) !important}
[data-testid="stTab"] *{color:var(--teal) !important;font-weight:700 !important;font-size:.85rem}
[data-testid="stTab"][aria-selected="true"]{background:var(--teal) !important}
[data-testid="stTab"][aria-selected="true"] *{color:var(--on-teal) !important}

/* ── segmented control (Revenue | Orders | Customers) ─── */
[data-testid="stButtonGroup"],[data-testid="stButtonGroup"] > div{background:var(--teal) !important;border-radius:var(--r-pill);
  padding:4px;gap:2px;width:fit-content;border:none !important}
[data-testid="stButtonGroup"] button{background:transparent !important;color:var(--on-teal) !important;border:none !important;
  box-shadow:none !important;border-radius:var(--r-pill) !important;font-weight:600}
[data-testid="stButtonGroup"] button *{color:inherit !important}
[data-testid="stButtonGroup"] button[aria-pressed="true"],[data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[data-testid$="Active"]{background:var(--card) !important;color:var(--teal) !important;font-weight:700}

/* ── inputs ────────────────────────────────────────────── */
[data-testid="stSelectbox"] > div > div,[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stTextInput"] [data-baseweb="input"],[data-testid="stTextInputRootElement"],[data-testid="stChatInput"] > div{
  background:var(--card) !important;border:1.5px solid var(--line) !important;border-radius:var(--r-pill) !important}
[data-testid="stSelectbox"] [data-baseweb="select"],[data-testid="stSelectbox"] [data-baseweb="select"] div,
[data-testid="stSelectbox"] [data-baseweb="select"] input,[data-testid="stSelectbox"] > div > div *{
  background-color:transparent !important;color:var(--ink) !important;-webkit-text-fill-color:var(--ink)}
[data-testid="stSelectbox"] svg{fill:var(--teal) !important;color:var(--teal) !important}
[data-testid="stTextInput"] input,[data-testid="stTextInput"] [data-baseweb="base-input"]{
  background:transparent !important;color:var(--ink) !important;-webkit-text-fill-color:var(--ink)}
[data-testid="stTextInput"] input::placeholder{color:var(--muted) !important;-webkit-text-fill-color:var(--muted)}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,[data-testid="stTextInputRootElement"]:focus-within{border-color:var(--teal) !important}
[data-testid="stChatInput"] textarea{background:transparent !important;color:var(--ink) !important;-webkit-text-fill-color:var(--ink)}
[data-testid="stChatInput"] button{background:var(--teal) !important;border-radius:14px !important}
[data-testid="stChatInput"] button svg{fill:var(--on-teal) !important;color:var(--on-teal) !important}
[role="listbox"],[role="listbox"] *,[role="option"],[data-baseweb="popover"],[data-baseweb="popover"] > div,
[data-baseweb="popover"] ul,[data-baseweb="popover"] li,[data-testid="stSelectboxVirtualDropdown"],
body > div:has(> [role="listbox"]),body > div:has(> div > [role="listbox"]){background-color:var(--card) !important;color:var(--ink) !important}
[role="option"]:hover,[role="option"][aria-selected="true"],[data-baseweb="popover"] li:hover,
[data-baseweb="popover"] li[aria-selected="true"]{background-color:#D3E9E6 !important}

/* ── icons ─────────────────────────────────────────────── */
.ic{display:inline-block;width:1em;height:1em;flex:none;background:currentColor;vertical-align:middle;
  -webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center;
  -webkit-mask-size:contain;mask-size:contain}
/* square light tile with a teal icon (the reference's arrow buttons) */
.bz-gi{width:var(--s,60px);height:var(--s,60px);flex:none;border-radius:30%;display:grid;place-items:center;
  background:var(--card);box-shadow:var(--inset),0 10px 18px -10px rgba(0,0,0,.45)}
.bz-gi .orb{display:none}
.bz-gi .glass{display:contents}
.bz-gi .ic{width:46%;height:46%;color:var(--teal)}

/* ── page header: teal hero block with condensed title ─ */
.bz-head{position:relative;display:flex;align-items:center;gap:1.1rem;margin:.2rem 0 1.4rem;padding:1.4rem 1.5rem;
  background:var(--teal);border-radius:var(--r-panel);box-shadow:var(--lift);overflow:hidden}
.bz-head::after{content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;
  border:34px solid rgba(154,215,207,.08)}
.stApp .bz-head h1{margin:0;padding:0;font-family:'Big Shoulders Display','Montserrat',sans-serif !important;font-weight:800 !important;
  font-size:clamp(2.1rem,7vw,3.4rem);line-height:.95;letter-spacing:.02em;text-transform:uppercase;color:var(--on-teal) !important}
.bz-head p{margin:.45rem 0 0;color:var(--on-teal-muted);font-size:.92rem;max-width:62ch}

/* ── top bar ───────────────────────────────────────────── */
.st-key-bz_search [data-baseweb="input"],.st-key-bz_search [data-testid="stTextInputRootElement"]{background:var(--teal) !important;border:none !important;box-shadow:var(--lift)}
.st-key-bz_search input{height:48px;padding-left:46px !important;color:var(--on-teal) !important;-webkit-text-fill-color:var(--on-teal) !important;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23A9C9C5' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m21 21-4.3-4.3'/%3E%3C/svg%3E") no-repeat 16px center/18px !important}
.st-key-bz_search input::placeholder{color:var(--on-teal-muted) !important;-webkit-text-fill-color:var(--on-teal-muted) !important}
.bz-user{margin-left:auto;width:fit-content;display:flex;align-items:center;gap:.6rem;padding:.35rem 1.1rem .35rem .4rem;
  background:var(--teal);border-radius:var(--r-pill);color:var(--on-teal);font-weight:700;box-shadow:var(--lift)}
.bz-user .av{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;color:var(--teal);font-weight:800;background:var(--card)}
.bz-sr{margin:.2rem 0 .4rem}
.bz-sr h5{margin:.2rem 0 .5rem;font-size:.8rem;color:var(--teal);font-weight:700}
.bz-sr .r{display:flex;align-items:center;gap:.8rem;padding:.45rem 0;border-top:1px solid var(--line);font-size:.9rem}
.bz-sr .r:first-of-type{border-top:none}.bz-sr .r b{font-weight:600}.bz-sr .r .sp{margin-left:auto;color:var(--muted)}

/* ── home ──────────────────────────────────────────────── */
.bz-hello{background:var(--teal);border-radius:var(--r-panel);padding:1.3rem 1.5rem;box-shadow:var(--lift)}
.bz-hello small{display:block;color:var(--on-teal-muted);font-size:.95rem;margin-bottom:.15rem;font-weight:500}
.stApp .bz-hello h1{margin:0;font-family:'Big Shoulders Display','Montserrat',sans-serif !important;font-weight:800 !important;
  text-transform:uppercase;letter-spacing:.02em;font-size:clamp(2.2rem,7vw,3.4rem);line-height:.95;color:var(--on-teal) !important}
.bz-hello p{margin:.5rem 0 0;color:var(--on-teal-muted)}
.st-key-period [data-baseweb="select"] > div{height:48px;font-weight:600}

.bz-kpi{background:var(--teal);border-radius:var(--r-card);padding:1rem 1.1rem .9rem;box-shadow:var(--lift);height:100%;--c:var(--pale) !important}
.bz-kpi .top{display:flex;align-items:center;gap:.65rem;color:var(--on-teal-muted);font-size:.88rem;font-weight:600}
.bz-kpi .val{font-size:1.8rem;font-weight:800;letter-spacing:-.02em;margin:.7rem 0 .45rem;line-height:1.1;color:var(--on-teal)}
.bz-kpi .delta{display:flex;align-items:center;gap:.45rem;font-size:.78rem;color:var(--on-teal-muted);flex-wrap:wrap}
.bz-ki{width:40px;height:40px;border-radius:13px;display:grid;place-items:center;flex:none;font-size:20px;
  background:var(--card);color:var(--teal);box-shadow:var(--inset)}
.chip{display:inline-block;padding:.14rem .55rem;border-radius:var(--r-pill);font-weight:700;font-size:.76rem}
.chip.up{background:var(--green-soft);color:var(--green)}.chip.down{background:var(--red-soft);color:var(--red)}
.chip.flat{background:var(--card-2);color:var(--muted)}
.spark{position:relative;height:46px;margin-top:.6rem;color:var(--c)}
.spark .a,.spark .l{position:absolute;inset:0;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;
  -webkit-mask-size:100% 100%;mask-size:100% 100%}
.spark .a{background:linear-gradient(180deg,var(--c),transparent);opacity:.3}
.spark .l{background:var(--c)}
.bz-kpi .spark{color:var(--pale)}.bz-kpi .spark .a,.bz-kpi .spark .l{--c:var(--pale)}

.bz-ch h3{margin:0;font-size:1.06rem;font-weight:700 !important;color:var(--teal)}
.bz-ch p{margin:.2rem 0 .7rem;color:var(--muted);font-size:.84rem}
.bz-ch .row{display:flex;align-items:center;gap:.6rem}
.bz-ch .row .ic{font-size:20px;color:var(--teal)}
.st-key-card-ai .bz-ch h3,.st-key-card-ai .bz-ch .row .ic{color:var(--on-teal) !important}

/* top products table */
.bz-tw{overflow-x:auto}
.bz-t{min-width:540px;font-size:.84rem}
.bz-t .tr{display:grid;grid-template-columns:22px minmax(150px,2.6fr) .9fr 1.15fr 1.15fr 1.25fr;gap:.6rem;align-items:center;
  padding:.55rem 0;border-top:1px solid var(--line)}
.bz-t .th{border-top:none;color:var(--muted);font-size:.74rem;font-weight:700;padding-top:0}
.bz-p{display:flex;align-items:center;gap:.7rem;min-width:0}
.bz-p .im{position:relative;width:42px;height:42px;border-radius:12px;background:var(--card-2);flex:none;overflow:hidden;
  display:grid;place-items:center;color:var(--mid);font-size:18px}
.bz-p .im img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:#fff}
.bz-p b{display:block;font-weight:600;font-size:.84rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bz-p span.s{display:block;color:var(--muted);font-size:.72rem}
.bz-p > div:last-child{min-width:0}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:.35rem;background:var(--c)}
.st-ok{--c:#16A34A}.st-low{--c:#E39B4B}.st-out{--c:#DC2626}.st-na{--c:#8CA6A3}
.bz-t .tr .tc{display:flex;align-items:center;gap:.4rem}
.bz-t .spark{height:24px;margin:0;width:56px;flex:none}
.chip .ic,.up-t .ic,.down-t .ic{width:.9em;height:.9em;vertical-align:-.1em}
.up-t{color:var(--green);font-weight:700}.down-t{color:var(--red);font-weight:700}
.bz-note{margin:.6rem 0 0;color:var(--muted);font-size:.72rem}

/* recent orders */
.bz-o{font-size:.84rem}
.bz-o .tr{display:grid;grid-template-columns:minmax(70px,1fr) .9fr 1.5fr 1fr;gap:.5rem;align-items:center;padding:.62rem 0;border-top:1px solid var(--line)}
.bz-o .tr:first-child{border-top:none}
.bz-o .id{font-weight:700;color:var(--teal)}
.pill{display:inline-block;padding:.14rem .7rem;border-radius:var(--r-pill);font-size:.72rem;font-weight:700;
  background:transparent;color:var(--teal);border:1.5px solid var(--teal);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.pill.high{background:var(--teal);color:var(--on-teal)}.pill.med{background:var(--card-2);color:var(--teal);border-color:var(--line)}
.bz-o .when{color:var(--muted);font-size:.76rem;text-align:right}

/* quick actions + action plan: whole row is a link, with the teal square arrow */
[class*="st-key-qa-"],[class*="st-key-ap-"]{position:relative;border-radius:20px;background:var(--card-2);
  box-shadow:var(--inset);margin-bottom:.15rem;transition:background .15s ease}
[class*="st-key-qa-"]:hover,[class*="st-key-ap-"]:hover{background:#fff}
[class*="st-key-qa-"]:focus-within,[class*="st-key-ap-"]:focus-within{outline:3px solid var(--mid)}
[class*="st-key-qa-"] [data-testid="stElementContainer"],[class*="st-key-ap-"] [data-testid="stElementContainer"]{position:static}
[class*="st-key-qa-"] [data-testid="stPageLink"],[class*="st-key-ap-"] [data-testid="stPageLink"]{position:absolute;inset:0;margin:0;width:100%}
[class*="st-key-qa-"] [data-testid="stPageLink"] a,[class*="st-key-ap-"] [data-testid="stPageLink"] a{
  position:absolute;inset:0;opacity:0;padding:0;min-height:0;width:100%;border:none}
.bz-qa{display:flex;align-items:center;gap:.9rem;padding:.75rem .8rem .75rem 1rem}
.bz-qa > .ic{font-size:22px;color:var(--teal)}
.bz-qa b{display:block;font-weight:700;font-size:.88rem;color:var(--ink)}
.bz-qa span.s{display:block;color:var(--muted);font-size:.76rem}
.bz-qa .go,.bz-ap .go{margin-left:auto;width:34px;height:34px;border-radius:11px;flex:none;display:grid;place-items:center;
  background:var(--teal);color:var(--on-teal);font-size:16px}
.bz-ap{display:flex;align-items:center;gap:.8rem;padding:.7rem .8rem .7rem .9rem}
.bz-ap .n{width:26px;height:26px;border-radius:50%;display:grid;place-items:center;flex:none;font-size:.75rem;font-weight:800;
  background:var(--teal);color:var(--on-teal)}
.bz-ap b{display:block;font-weight:700;font-size:.84rem;color:var(--ink)}
.bz-ap span.s{display:block;color:var(--muted);font-size:.74rem}
.bz-ap > div:nth-child(2){min-width:0;flex:1}
.bz-ap .pill{flex:none;overflow:visible;max-width:none}
.bz-ap .go{margin-left:.2rem}

/* ── charts: card-coloured, whatever theme Streamlit picked ── */
[data-testid="stPlotlyChart"] > div,.js-plotly-plot,.plotly,.plot-container,.svg-container{background:transparent !important}
.js-plotly-plot .main-svg{background:transparent !important}
.js-plotly-plot .main-svg .bg{fill:var(--card) !important}
.js-plotly-plot .gridlayer path{stroke:#D6E3E1 !important}
.js-plotly-plot .zerolinelayer path{stroke:#C2D4D2 !important}
.js-plotly-plot .xtick text,.js-plotly-plot .ytick text,.js-plotly-plot .legend text{fill:var(--muted) !important}
.js-plotly-plot .gtitle{fill:var(--teal) !important}
[data-testid="stSlider"] [data-testid="stTickBarMin"],[data-testid="stSlider"] [data-testid="stTickBarMax"]{color:var(--muted)}

@media (max-width:760px){.js-plotly-plot .modebar-container{display:none !important}}
/* ── buy list rows (Sales Forecast) ──────────────────── */
.bz-buylist{display:grid;gap:.55rem}
.bz-buy{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:.8rem;align-items:center;padding:.8rem .9rem;
  border-radius:20px;background:var(--card-2);box-shadow:var(--inset)}
.bz-buy .pi{width:40px;height:40px;border-radius:13px;background:var(--teal);display:grid;place-items:center;align-self:start}
.bz-buy .pi .ic{width:20px;height:20px;color:var(--on-teal)}
.bz-buy .tx{min-width:0;display:flex;flex-direction:column;gap:.12rem}
.bz-buy .tx b{font-weight:700;font-size:.9rem;color:var(--ink);line-height:1.25}
.bz-buy .why{font-size:.78rem;color:var(--ink)}
.bz-buy .meta{font-size:.72rem;color:var(--muted)}
.bz-buy .src{font-size:.74rem;font-weight:700;color:var(--teal);text-decoration:underline;width:fit-content}
.bz-buy .bd{width:fit-content;font-size:.66rem;font-weight:800;letter-spacing:.03em;padding:.1rem .55rem;border-radius:var(--r-pill);margin-bottom:.15rem}
.bz-buy .bd.out{background:var(--red-soft);color:var(--red)}.bz-buy .bd.low{background:var(--amber-soft);color:var(--amber)}
.bz-buy .bd.hot{background:#E39B4B;color:#fff}.bz-buy .bd.new{background:var(--teal);color:var(--on-teal)}
.bz-buy .bd.ok{background:var(--card);color:var(--muted)}
.bz-buy .q{text-align:right;min-width:74px}
.bz-buy .q small{display:block;font-size:.66rem;font-weight:800;letter-spacing:.06em;color:var(--muted);text-transform:uppercase}
.bz-buy .q strong{display:block;font-size:1.35rem;font-weight:800;color:var(--teal);line-height:1.1}
.bz-buy .q span{display:block;font-size:.7rem;color:var(--muted);white-space:nowrap}
@media (max-width:420px){.bz-buy{grid-template-columns:minmax(0,1fr) auto}.bz-buy .pi{display:none}}

/* ── first-load screen: a cart catching products ─────── */
.bz-load{position:fixed;inset:0;z-index:999990;display:grid;place-items:center;padding:1.5rem;
  background:radial-gradient(900px 600px at 50% 20%,#11605B 0,var(--teal) 60%);animation:bzfade .25s ease-out}
@keyframes bzfade{from{opacity:0}to{opacity:1}}
.bz-load .inner{width:min(360px,100%);text-align:center}
.bz-load .stage{position:relative;height:150px;margin:0 auto 1.2rem;width:220px}
.bz-load .cart{position:absolute;left:50%;bottom:18px;width:84px;height:84px;margin-left:-42px;border-radius:26px;
  background:var(--card);display:grid;place-items:center;box-shadow:inset 0 2px 0 #fff,0 16px 26px -14px rgba(0,0,0,.6);
  animation:bzbob .9s ease-in-out infinite}
.bz-load .cart .ic{width:44px;height:44px;color:var(--teal)}
@keyframes bzbob{0%,100%{transform:translateY(0)}45%{transform:translateY(3px) scale(1.03,.97)}}
.bz-load .road{position:absolute;left:0;right:0;bottom:6px;height:4px;border-radius:4px;opacity:.55;
  background:repeating-linear-gradient(90deg,var(--pale) 0 16px,transparent 16px 30px);animation:bzroad .7s linear infinite}
@keyframes bzroad{to{background-position:-30px 0}}
.bz-load .drop{position:absolute;left:50%;top:0;margin-left:-17px;opacity:0;animation:bzdrop 2.7s cubic-bezier(.5,0,.75,.4) infinite}
.bz-load .drop .pic{width:34px;height:34px;border-radius:50%;background:var(--pale);display:grid;place-items:center}
.bz-load .drop .ic{width:17px;height:17px;color:var(--teal)}
.bz-load .d1{--x:-46px}.bz-load .d2{--x:4px;animation-delay:.9s}.bz-load .d3{--x:48px;animation-delay:1.8s}
@keyframes bzdrop{0%{opacity:0;transform:translate(var(--x),-10px) rotate(-20deg)}
  12%{opacity:1}55%{opacity:1;transform:translate(0,68px) rotate(10deg)}62%,100%{opacity:0;transform:translate(0,78px) scale(.6)}}
.stApp .bz-load h2{margin:0 0 .5rem;color:var(--on-teal) !important;font-family:'Big Shoulders Display','Montserrat',sans-serif !important;
  font-weight:800 !important;text-transform:uppercase;letter-spacing:.03em;font-size:2.3rem;line-height:1}
.bz-load .msgs{position:relative;height:1.5em;color:var(--on-teal-muted);font-weight:600;font-size:.95rem}
.bz-load .msgs span{position:absolute;inset:0;opacity:0;animation:bzmsg 9.6s infinite;animation-delay:calc(var(--i) * 2.4s)}
@keyframes bzmsg{0%{opacity:0;transform:translateY(6px)}4%,21%{opacity:1;transform:none}25%,100%{opacity:0;transform:translateY(-6px)}}
.bz-load .bar{height:6px;margin:1.3rem auto 0;width:70%;border-radius:6px;background:rgba(234,243,242,.15);overflow:hidden}
.bz-load .bar i{display:block;height:100%;width:40%;border-radius:6px;background:var(--pale);animation:bzbar 1.4s ease-in-out infinite}
@keyframes bzbar{0%{transform:translateX(-100%)}100%{transform:translateX(250%)}}
@media (prefers-reduced-motion:reduce){.bz-load *{animation:none !important}.bz-load .msgs span:first-child,.bz-load .drop{opacity:1}}
@media (prefers-reduced-motion:reduce){*{transition:none !important}}
""".replace("LOGO_URI", LOGO)


def _plotly_template():
    t = go.layout.Template()
    axis = dict(gridcolor="#D6E3E1", zerolinecolor="#C2D4D2", linecolor="#C2D4D2", tickfont=dict(color="#4E6B69", size=11))
    t.layout = go.Layout(
        font=dict(family="Montserrat, Segoe UI, sans-serif", color="#0A2E2C"),
        paper_bgcolor=CARD, plot_bgcolor=CARD, colorway=PALETTE,
        xaxis=axis, yaxis=axis, legend=dict(bgcolor="rgba(0,0,0,0)"),
        title=dict(font=dict(size=15, color="#0B4F4C")), margin=dict(l=12, r=12, t=48, b=12),
        hoverlabel=dict(bgcolor="#0B4F4C", bordercolor="#0B4F4C", font=dict(color="#EAF3F2")),
        colorscale=dict(sequential=[[0, "#EEF4F3"], [0.5, "#7FC8BF"], [1, "#0B4F4C"]]))
    return t


def _patch_plotly():
    """Charts use our template, so switch off Streamlit's chart theme override by default."""
    from streamlit.delta_generator import DeltaGenerator
    if getattr(DeltaGenerator.plotly_chart, "_bazaar", False):
        return
    orig = DeltaGenerator.plotly_chart

    def wrapped(self, *a, **k):
        k.setdefault("theme", None)
        return orig(self, *a, **k)

    wrapped._bazaar = True
    DeltaGenerator.plotly_chart = wrapped
    st.plotly_chart = lambda *a, **k: wrapped(st._main, *a, **k)


def apply():
    """Inject CSS + chart template. Call once in app.py, after set_page_config."""
    pio.templates["bazaar"] = _plotly_template()
    pio.templates.default = "bazaar"
    try:
        _patch_plotly()
    except Exception:  # charts still work, just with Streamlit's default look
        pass
    st.html(f"<style>{CSS}</style>")


def svg_uri(inner: str, w: int = 24, h: int = 24, stroke: float = 1.9, fill: str = "none", par: str = "") -> str:
    """URL-encoded SVG data URI (used as a CSS mask)."""
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' {par} fill='{fill}' stroke='black' "
           f"stroke-width='{stroke}' stroke-linecap='round' stroke-linejoin='round'>{inner}</svg>")
    return "data:image/svg+xml," + quote(svg.replace('"', "'"), safe="")


def mask_style(uri: str) -> str:
    return f"-webkit-mask-image:url({uri});mask-image:url({uri})"


def icon(name: str) -> str:
    return f'<span class="ic" aria-hidden="true" style="{mask_style(svg_uri(ICONS[name]))}"></span>'


def glass_icon(name: str, tint: str = "orange", size: int = 60) -> str:
    c1, c2 = TINTS[tint]
    return (f'<div class="bz-gi" style="--s:{size}px;--c1:{c1};--c2:{c2}"><div class="orb"></div>'
            f'<div class="glass">{icon(name)}</div></div>')


def header(page: str, title: str, caption: str):
    ic, tint = PAGES[page]
    st.html(f'<div class="bz-head">{glass_icon(ic, tint, 56)}'
            f'<div><h1>{escape(title)}</h1><p>{escape(caption)}</p></div></div>')
