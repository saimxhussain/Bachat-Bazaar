"""Loading + cleaning the sales data.

The raw Excel file takes ~25 s to parse, so the cleaned table is saved as data/retail_clean.parquet
(3.5 MB, loads in ~0.1 s). The parquet remembers the size of the Excel file it came from; if the Excel
file is replaced, the parquet is rebuilt automatically.

warm_up() starts loading in a background thread (called from the login screen), so the data is usually
ready before the user has finished signing in.
"""
import os
import threading
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CLEAN = DATA_DIR / "retail_clean.parquet"


def gbp_to_pkr() -> float:
    """Rupees per pound. The source data is in GBP; the whole app shows PKR.
    Set GBP_TO_PKR in Streamlit secrets or the environment to use today's rate."""
    try:
        v = st.secrets.get("GBP_TO_PKR", "")
    except Exception:
        v = ""
    try:
        return float(v or os.getenv("GBP_TO_PKR") or 375.0)
    except ValueError:
        return 375.0

_lock = threading.Lock()
_df: pd.DataFrame | None = None
_thread: threading.Thread | None = None


def _source() -> Path:
    files = sorted(DATA_DIR.glob("*.xlsx"))
    if not files:
        raise FileNotFoundError("Put 'Online Retail.xlsx' inside the data/ folder.")
    return files[0]


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df["InvoiceNo"] = df.InvoiceNo.astype(str)
    df["StockCode"] = df.StockCode.astype(str)
    df = df[~df.InvoiceNo.str.startswith("C")]                 # drop cancellations
    df = df[(df.Quantity > 0) & (df.Quantity < 10000) & (df.UnitPrice > 0)]  # drop bad rows + the 74k-unit order that was cancelled
    df = df[df.StockCode.str.match(r"^\d{5}")]                 # real products only (no POST, M, D...)
    df = df[df.InvoiceDate < "2011-12-09"]                     # last day is partial
    df = df.dropna(subset=["Description"]).copy()
    df["Description"] = df.Description.str.strip().str.title()
    df["Revenue"] = df.Quantity * df.UnitPrice
    df["Date"] = df.InvoiceDate.dt.normalize()
    return df.reset_index(drop=True)


def _read_clean(src: Path) -> pd.DataFrame | None:
    """The saved clean table, if it was built from this exact Excel file."""
    try:
        meta = pq.read_schema(CLEAN).metadata or {}
        if meta.get(b"source_bytes") != str(src.stat().st_size).encode():
            return None
        df = pq.read_table(CLEAN).to_pandas()
        df["Description"] = df.Description.astype(object)       # same dtype as a fresh Excel load
        return df
    except Exception:
        return None


def _write_clean(df: pd.DataFrame, src: Path):
    try:
        t = pa.Table.from_pandas(df, preserve_index=False)
        t = t.replace_schema_metadata({**(t.schema.metadata or {}), b"source_bytes": str(src.stat().st_size).encode()})
        pq.write_table(t, CLEAN, compression="zstd")
    except Exception:
        pass  # read-only disk: we just parse Excel again next time


def _load() -> pd.DataFrame:
    global _df
    with _lock:
        if _df is None:
            src = _source()
            df = _read_clean(src)
            if df is None:
                df = _clean(pd.read_excel(src))
                _write_clean(df, src)
            _df = df
        return _df


def warm_up():
    """Start loading in the background (no-op if already loaded or loading)."""
    global _thread
    if _df is None and (_thread is None or not _thread.is_alive()):
        _thread = threading.Thread(target=lambda: _safe(_load), daemon=True)
        _thread.start()


def _safe(fn):
    try:
        fn()
    except Exception:
        pass  # load_data() will raise it again and show the message


def is_ready() -> bool:
    return _df is not None


@st.cache_data(show_spinner=False)
def load_data(rate: float | None = None) -> pd.DataFrame:
    """Cleaned sales, with UnitPrice and Revenue in Pakistani rupees."""
    try:
        df = _load().copy()
    except FileNotFoundError as e:
        st.error(str(e))
        st.stop()
    rate = rate or gbp_to_pkr()
    df["UnitPrice"] = df.UnitPrice * rate
    df["Revenue"] = df.Revenue * rate
    return df
