import os

import streamlit as st
from openai import OpenAI

from core.tools import TOOLS, run_tool, store_overview

MODEL = "openai/gpt-4o-mini"
MAX_TOOL_ROUNDS = 5
SYSTEM = ("You are a sales advisor for a small general store owner. You can see the store's full sales data "
          "through the tools provided. Rules:\n"
          "- For any question about specific products, dates, months, countries, customers or numbers that are "
          "not already in the context below, CALL A TOOL first. Never guess or invent numbers.\n"
          "- 'Today' means the last date in the data, not the real date. Convert phrases like 'last month' or "
          "'this week' into ISO dates relative to that.\n"
          "- Product names are in Title Case; search with one or two key words (e.g. 'lantern', 'cake stand').\n"
          "- Be concise and concrete, plain language, no jargon. Money is in Pakistani rupees (Rs); write amounts like Rs 12,500. "
          "When asked for advice, give numbered actions with the expected impact.\n"
          "- Only say the data can't answer something after you have tried the tools.")


def _key():
    try:
        return st.secrets.get("OPENROUTER_API_KEY", "") or os.getenv("OPENROUTER_API_KEY", "")
    except Exception:
        return os.getenv("OPENROUTER_API_KEY", "")


@st.cache_data(show_spinner=False)
def _overview():
    return store_overview()


def ask(messages, context):
    key = _key()
    if not key or key.startswith("paste-"):
        return ("⚠️ The AI key is missing. Add OPENROUTER_API_KEY to .streamlit/secrets.toml "
                "(or to the app's Secrets on Streamlit Cloud) and restart the app.")
    system = f"{SYSTEM}\n\nSTORE OVERVIEW:\n{_overview()}\n\nTHIS PAGE'S RESULTS:\n{context}"
    convo = [{"role": "system", "content": system}] + messages[-8:]
    try:
        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key)
        for _ in range(MAX_TOOL_ROUNDS):
            r = client.chat.completions.create(model=MODEL, temperature=0.3, max_tokens=900,
                                               messages=convo, tools=TOOLS)
            msg = r.choices[0].message
            if not msg.tool_calls:
                return msg.content or "(no answer)"
            convo.append({"role": "assistant", "content": msg.content or "",
                          "tool_calls": [{"id": c.id, "type": "function",
                                          "function": {"name": c.function.name, "arguments": c.function.arguments}}
                                         for c in msg.tool_calls]})
            for c in msg.tool_calls:
                convo.append({"role": "tool", "tool_call_id": c.id,
                              "content": run_tool(c.function.name, c.function.arguments)})
        # out of tool rounds: ask for a final answer with what it has
        r = client.chat.completions.create(model=MODEL, temperature=0.3, max_tokens=900, messages=convo)
        return r.choices[0].message.content or "(no answer)"
    except Exception as e:
        return f"⚠️ AI request failed: {e}"


def chat_panel(context: str, page: str | None = None):
    """Chat box shown at the bottom of every page. `context` = this page's results as text.
    Each page keeps its own chat history, since each page gives the AI different results."""
    page = page or st.session_state.get("_page_key") or "main"
    st.divider()
    c1, c2 = st.columns([4, 1], vertical_alignment="center")
    c1.subheader("💬 Ask the AI advisor")
    hist = st.session_state.setdefault(f"chat_{page}", [])
    if hist and c2.button("Clear", key=f"clear_{page}", icon=":material/delete:"):
        hist.clear()
        st.rerun()
    st.caption("Ask anything about your sales — products, months, countries, customers, bundles.")
    for m in hist:
        st.chat_message(m["role"]).write(m["content"])
    if q := st.chat_input("e.g. What were my top 5 products last month?", key=f"input_{page}"):
        hist.append({"role": "user", "content": q})
        st.chat_message("user").write(q)
        with st.chat_message("assistant"):
            with st.spinner("Checking your data..."):
                a = ask(hist, context)
            st.write(a)
        hist.append({"role": "assistant", "content": a})
