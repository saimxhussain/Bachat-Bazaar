import hashlib
import hmac

import streamlit as st

from core.data import gbp_to_pkr, warm_up
from core.theme import LOGO, icon


def _h(p: str) -> str:
    return hashlib.sha256(p.encode()).hexdigest()


# username -> sha256(password). To add a user: USERS["name"] = _h("password")
USERS = {
    "imtiaz_001": "8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918",  # admin
}

TEAL = "#0B4F4C"

# Real best sellers from the dataset, with their usual price in GBP (shown in rupees), for the login shelf.
SHELF = [
    ("Regency Cakestand", 12.75, "gem"), ("Heart T-Light Holder", 2.95, "sparkle"),
    ("Party Bunting", 4.95, "tag"), ("Jumbo Bag Red Retrospot", 2.08, "bag"),
    ("Rabbit Night Light", 2.08, "sparkle"), ("Paper Chain Kit", 2.95, "box"),
    ("Bird Ornament", 1.69, "gem"), ("Chilli Lights", 5.75, "sparkle"),
    ("Spotty Bunting", 4.95, "tag"), ("Jumbo Bag Pink Polkadot", 2.08, "bag"),
    ("Record Cover Frame", 3.75, "box"), ("Keep Calm Doormat", 7.95, "tag"),
    ("Cake Tins Pantry", 4.95, "box"), ("Jam Making Set", 4.25, "cart"),
]


def _shelf_html() -> str:
    def chips(items):
        rate = gbp_to_pkr()
        one = "".join(f'<span class="chip"><span class="pic">{icon(ic)}</span><b>{name}</b><i>Rs {price * rate:,.0f}</i></span>'
                      for name, price, ic in items)
        return one + one          # two copies so the loop is seamless
    half = len(SHELF) // 2
    return (f'<div class="shelf" aria-hidden="true">'
            f'<div class="belt"><div class="track">{chips(SHELF[:half])}</div></div>'
            f'<div class="belt rev"><div class="track">{chips(SHELF[half:])}</div></div></div>')


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&family=Big+Shoulders+Display:wght@800&display=swap');
.stApp, .stApp :is(p,label,input,button,div) {{ font-family:'Montserrat','Segoe UI',sans-serif !important; }}
header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"], footer, [data-testid="InputInstructions"] {{ display:none !important; }}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    background: linear-gradient(180deg, {TEAL} 0, #0D5753 452px, #DCE7E6 452px) !important; }}
.block-container {{ max-width: 440px !important; padding: 2.4rem 1.1rem 3rem !important; }}

/* brand + title on the teal band */
.login-brand {{ display:flex; align-items:center; gap:.7rem; margin-bottom:1.6rem; }}
.login-brand img {{ width:40px; height:40px; border-radius:12px; box-shadow:0 8px 16px -8px rgba(0,0,0,.5); }}
.login-brand span {{ color:#EAF3F2; font-weight:800; font-size:1.05rem; letter-spacing:.01em; }}
[data-testid="stMarkdownContainer"] .login-head h1 {{ color:#EAF3F2 !important; font-family:'Big Shoulders Display','Montserrat',sans-serif !important;
    text-transform:uppercase; letter-spacing:.02em; font-size:3.4rem; line-height:.95; font-weight:800; margin:0 0 .5rem; padding:0; }}
.login-head p {{ color:#A9C9C5 !important; font-size:.92rem; font-weight:500; margin:0 0 1.5rem; line-height:1.45; max-width:30ch; }}

/* card */
[data-testid="stForm"] {{ background:#EEF4F3 !important; border:none !important; border-radius:30px !important;
    padding:26px 22px 22px !important;
    box-shadow:inset 0 2px 0 rgba(255,255,255,.9), 0 24px 44px -22px rgba(6,47,45,.65) !important; }}
[data-testid="stForm"] label p {{ color:#0B4F4C !important; font-size:.8rem !important; font-weight:700 !important; }}

/* inputs: one pill each, eye button inside */
[data-testid="stForm"] [data-testid="stTextInputRootElement"], [data-testid="stForm"] [data-baseweb="input"] {{
    background:#DCE7E6 !important; border:2px solid transparent !important; border-radius:999px !important;
    height:52px; overflow:hidden; transition:border-color .15s ease, background .15s ease; }}
[data-testid="stForm"] [data-testid="stTextInputRootElement"]:focus-within, [data-testid="stForm"] [data-baseweb="input"]:focus-within {{
    border-color:#0B4F4C !important; background:#fff !important; }}
[data-testid="stForm"] [data-testid="stTextInputRootElement"] > div, [data-testid="stForm"] [data-baseweb="base-input"] {{
    background:transparent !important; border:none !important; }}
[data-testid="stForm"] input {{ background:transparent !important; color:#0A2E2C !important; -webkit-text-fill-color:#0A2E2C;
    padding:0 20px !important; height:48px; font-size:.95rem !important; font-weight:500; }}
[data-testid="stForm"] input::placeholder {{ color:#6B8785 !important; -webkit-text-fill-color:#6B8785; }}
[data-testid="stForm"] [data-testid="stTextInputRootElement"] button, [data-testid="stForm"] [data-baseweb="input"] button {{
    background:transparent !important; border:none !important; margin-right:8px; color:#0B4F4C !important; }}
[data-testid="stForm"] [data-testid="stTextInputRootElement"] button svg {{ fill:#0B4F4C !important; }}

/* sign-in button: full width, tall, label left, light square arrow tile right */
[data-testid="stElementContainer"]:has([data-testid="stFormSubmitButton"]),
div:has(> [data-testid="stElementContainer"] [data-testid="stFormSubmitButton"]),
[data-testid="stFormSubmitButton"] {{ width:100% !important; max-width:100% !important; flex:1 1 100% !important; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button {{
    width:100% !important; height:58px; margin-top:.8rem; padding:0 7px 0 24px !important;
    display:flex !important; align-items:center;
    background:#0B4F4C !important; border:none !important; border-radius:999px !important;
    box-shadow:0 14px 26px -14px rgba(11,79,76,.9) !important; transition:background .15s ease, transform .1s ease; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button * {{ color:#EAF3F2 !important; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button > div,
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button > div > span {{
    width:100% !important; display:flex !important; flex-direction:row-reverse; justify-content:space-between !important;
    align-items:center; gap:.8rem; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button > div > span > span:first-child {{ width:auto !important; flex:none; margin:0 !important; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button p {{ font-size:1rem !important; font-weight:700 !important; letter-spacing:.04em; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button [data-testid="stIconMaterial"] {{
    width:44px; height:44px; border-radius:50%; display:grid; place-items:center; font-size:22px;
    background:#EEF4F3; color:#0B4F4C !important; margin:0 !important; box-shadow:inset 0 2px 0 #fff; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:hover {{ background:#0F625E !important; }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:active {{ transform:scale(.985); }}
[data-testid="stForm"] [data-testid="stFormSubmitButton"] button:focus-visible {{ outline:3px solid #2E9C93 !important; outline-offset:3px; }}

[data-testid="stForm"] [data-testid="stAlert"] {{ border-radius:18px !important; margin-top:.4rem; }}
[data-testid="stForm"] [data-testid="stAlert"] > div {{ background:#FADCD9 !important; border-radius:18px !important; }}
[data-testid="stForm"] [data-testid="stAlert"] * {{ color:#8A1C12 !important; font-size:.85rem; font-weight:600; }}
/* looping shelf of best sellers */
.shelf {{ margin:-.4rem -1.1rem 1.3rem; display:grid; gap:.55rem;
    -webkit-mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent);
            mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent); }}
.shelf .belt {{ overflow:hidden; }}
.shelf .track {{ display:flex; gap:.55rem; width:max-content; animation:shelf 38s linear infinite; }}
.shelf .rev .track {{ animation-direction:reverse; animation-duration:44s; }}
.shelf:hover .track, .shelf:active .track {{ animation-play-state:paused; }}
@keyframes shelf {{ from {{ transform:translateX(0); }} to {{ transform:translateX(calc(-50% - .275rem)); }} }}
.shelf .chip {{ display:inline-flex; align-items:center; gap:.5rem; padding:.42rem .9rem .42rem .45rem; border-radius:999px;
    background:rgba(234,243,242,.09); border:1px solid rgba(169,201,197,.28); white-space:nowrap; }}
.shelf .pic {{ width:26px; height:26px; border-radius:50%; background:#EEF4F3; display:grid; place-items:center; flex:none; }}
.ic {{ display:inline-block; background:currentColor; -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat;
    -webkit-mask-position:center; mask-position:center; -webkit-mask-size:contain; mask-size:contain; }}
.shelf .pic .ic {{ width:14px; height:14px; color:#0B4F4C; }}
.shelf .chip b {{ color:#EAF3F2; font-weight:600; font-size:.8rem; }}
.shelf .chip i {{ color:#9AD7CF; font-style:normal; font-weight:700; font-size:.78rem; }}
@media (prefers-reduced-motion:reduce) {{ .shelf .track {{ animation:none; }} }}
.login-foot {{ text-align:center; color:#4E6B69; font-size:.78rem; margin-top:1.4rem; font-weight:500; }}
@media (prefers-reduced-motion:reduce) {{ * {{ transition:none !important; }} }}
</style>
"""


def require_login():
    if st.session_state.get("user"):
        with st.sidebar:
            st.caption(f"Logged in as **{st.session_state['user']}**")
            if st.button("Log out", use_container_width=True):
                st.session_state.clear()
                st.rerun()
        return

    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        f'<div class="login-brand"><img src="{LOGO}" alt=""><span>Bachat Bazaar</span></div>'
        '<div class="login-head"><h1>Sign in</h1>'
        '<p>Your sales, stock and customers in one place.</p></div>',
        unsafe_allow_html=True,
    )
    st.html(_shelf_html())
    warm_up()   # start loading the sales data while the user types
    with st.form("login"):
        u = st.text_input("Username", placeholder="Enter your username", autocomplete="username")
        p = st.text_input("Password", type="password", placeholder="Enter your password", autocomplete="current-password")
        msg = st.empty()   # errors show inside the card, right above the button
        ok = st.form_submit_button("Sign in", icon=":material/arrow_forward:")
    st.markdown('<div class="login-foot">Sales assistant for general stores</div>', unsafe_allow_html=True)

    if ok and not (u.strip() and p):
        msg.error("Enter your username and password.", icon=":material/info:")
    elif ok:
        key = u.strip().lower()
        stored = USERS.get(key)
        if stored and hmac.compare_digest(stored, _h(p)):
            st.session_state["user"] = key
            st.rerun()
        else:
            msg.error("Wrong username or password. Check both and try again.", icon=":material/lock:")
    st.stop()
