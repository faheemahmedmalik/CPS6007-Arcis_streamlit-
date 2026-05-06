"""
=============================================================
ARCIS FINANCIAL — Cryptographic Audit Trail (Web)
Streamlit dashboard wrapping the original blockchain.py
CPS6007 — Trust & Transparency at Scale
=============================================================
"""

import io
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from blockchain_core import (
    ArcisBlockchain,
    generate_automatic_transactions,
    build_audit_trail_rows,
)


# ════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Arcis Financial — Cryptographic Ledger",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ════════════════════════════════════════════════════════════
#  CUSTOM CSS — premium dark look
# ════════════════════════════════════════════════════════════

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

/* Base */
html, body, [class*="css"]  {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

.stApp {
    background:
        radial-gradient(ellipse at top left, rgba(0, 217, 255, 0.08), transparent 50%),
        radial-gradient(ellipse at bottom right, rgba(183, 148, 246, 0.08), transparent 50%),
        #0a0e1a;
}

/* Hide Streamlit chrome */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* HERO BANNER */
.hero {
    background: linear-gradient(135deg, rgba(0, 217, 255, 0.12), rgba(183, 148, 246, 0.12));
    border: 1px solid rgba(0, 217, 255, 0.25);
    border-radius: 18px;
    padding: 2.2rem 2.4rem;
    margin-bottom: 1.6rem;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: '';
    position: absolute;
    top: -50%; right: -10%;
    width: 400px; height: 400px;
    background: radial-gradient(circle, rgba(0, 217, 255, 0.15), transparent 70%);
    pointer-events: none;
}
.hero-eyebrow {
    color: #00d9ff;
    font-size: 0.78rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    font-weight: 600;
    margin-bottom: 0.6rem;
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 800;
    color: #f1f5f9;
    margin: 0 0 0.5rem 0;
    line-height: 1.15;
    letter-spacing: -0.02em;
}
.hero-title .accent {
    background: linear-gradient(90deg, #00d9ff, #b794f6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.hero-sub {
    color: #94a3b8;
    font-size: 1.02rem;
    max-width: 720px;
    line-height: 1.55;
    margin: 0;
}
.hero-meta {
    margin-top: 1.2rem;
    display: flex;
    gap: 0.6rem;
    flex-wrap: wrap;
}
.hero-tag {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    color: #cbd5e1;
    padding: 0.32rem 0.85rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 500;
}

/* CARDS */
.card {
    background: linear-gradient(180deg, rgba(19, 26, 46, 0.85), rgba(15, 21, 38, 0.85));
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 14px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.2s ease;
}
.card:hover {
    border-color: rgba(0, 217, 255, 0.3);
    transform: translateY(-1px);
}

.card-genesis { border-left: 3px solid #10b981; }
.card-valid   { border-left: 3px solid #00d9ff; }
.card-tampered{
    border-left: 3px solid #ef4444;
    background: linear-gradient(180deg, rgba(50, 19, 26, 0.85), rgba(38, 15, 21, 0.85));
}

.block-head {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 0.8rem;
}
.block-num {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    color: #f1f5f9;
    font-size: 1.05rem;
}
.block-badge {
    padding: 0.22rem 0.7rem;
    border-radius: 999px;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.badge-genesis  { background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3);}
.badge-valid    { background: rgba(0, 217, 255, 0.12); color: #00d9ff; border: 1px solid rgba(0, 217, 255, 0.3);}
.badge-tampered { background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3);}

.block-row { display: flex; gap: 1.5rem; flex-wrap: wrap; margin-bottom: 0.4rem;}
.block-cell { display: flex; flex-direction: column; min-width: 130px;}
.cell-label {
    font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.1em;
    color: #64748b; font-weight: 600; margin-bottom: 0.15rem;
}
.cell-value {
    color: #e2e8f0; font-size: 0.92rem; font-weight: 500;
}
.hash-row {
    margin-top: 0.7rem; padding-top: 0.7rem;
    border-top: 1px dashed rgba(255, 255, 255, 0.08);
}
.hash-line {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #94a3b8;
    word-break: break-all;
    margin: 0.15rem 0;
}
.hash-key { color: #64748b; margin-right: 0.5rem; }
.hash-val { color: #cbd5e1; }
.hash-val-tampered { color: #f87171; font-weight: 600; }

/* METRIC CARDS */
.metric-card {
    background: linear-gradient(180deg, rgba(19, 26, 46, 0.7), rgba(15, 21, 38, 0.7));
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 14px;
    padding: 1.2rem 1.3rem;
    height: 100%;
}
.metric-label {
    color: #94a3b8;
    font-size: 0.78rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.5rem;
}
.metric-value {
    color: #f1f5f9;
    font-size: 1.85rem;
    font-weight: 700;
    line-height: 1;
    font-family: 'JetBrains Mono', monospace;
}
.metric-sub {
    color: #64748b;
    font-size: 0.78rem;
    margin-top: 0.4rem;
}
.metric-accent { color: #00d9ff !important; }
.metric-success{ color: #34d399 !important; }
.metric-danger { color: #f87171 !important; }

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1424, #0a0e1a);
    border-right: 1px solid rgba(255, 255, 255, 0.04);
}
section[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }

.sidebar-brand {
    display: flex; align-items: center; gap: 0.6rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    margin-bottom: 1rem;
}
.brand-mark {
    width: 36px; height: 36px;
    border-radius: 9px;
    background: linear-gradient(135deg, #00d9ff, #b794f6);
    display: flex; align-items: center; justify-content: center;
    font-weight: 800; color: #0a0e1a; font-size: 1.1rem;
}
.brand-name {
    font-weight: 700; color: #f1f5f9; font-size: 1.05rem;
    line-height: 1;
}
.brand-sub {
    font-size: 0.7rem; color: #64748b; margin-top: 0.2rem;
}

.sidebar-section-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #64748b;
    font-weight: 600;
    margin: 1.2rem 0 0.6rem 0;
}

/* BUTTONS */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    border: 1px solid rgba(255, 255, 255, 0.1);
    transition: all 0.2s ease;
    padding: 0.55rem 1rem;
}
.stButton > button:hover {
    border-color: #00d9ff;
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(0, 217, 255, 0.15);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #00d9ff, #0099cc);
    color: #0a0e1a;
    border: none;
    font-weight: 700;
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #00e5ff, #00b3e6);
    box-shadow: 0 6px 20px rgba(0, 217, 255, 0.35);
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.3rem;
    background: rgba(255, 255, 255, 0.02);
    padding: 0.4rem;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.04);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 0.55rem 1.1rem;
    color: #94a3b8;
    font-weight: 500;
    background: transparent;
    border: none;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(0, 217, 255, 0.15), rgba(183, 148, 246, 0.1)) !important;
    color: #00d9ff !important;
    font-weight: 600;
}

/* INFO PANELS */
.info-panel {
    background: rgba(0, 217, 255, 0.05);
    border: 1px solid rgba(0, 217, 255, 0.18);
    border-left: 3px solid #00d9ff;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    color: #cbd5e1;
    font-size: 0.92rem;
    margin: 0.6rem 0 1rem 0;
}
.warn-panel {
    background: rgba(245, 158, 11, 0.06);
    border: 1px solid rgba(245, 158, 11, 0.22);
    border-left: 3px solid #f59e0b;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    color: #fde68a;
    font-size: 0.92rem;
    margin: 0.6rem 0 1rem 0;
}
.danger-panel {
    background: rgba(239, 68, 68, 0.06);
    border: 1px solid rgba(239, 68, 68, 0.25);
    border-left: 3px solid #ef4444;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    color: #fecaca;
    font-size: 0.92rem;
    margin: 0.6rem 0 1rem 0;
}
.success-panel {
    background: rgba(16, 185, 129, 0.06);
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-left: 3px solid #10b981;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    color: #a7f3d0;
    font-size: 0.92rem;
    margin: 0.6rem 0 1rem 0;
}

/* SECTION HEADINGS */
.section-h {
    font-size: 1.35rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 0.5rem 0 0.2rem 0;
    letter-spacing: -0.01em;
}
.section-sub {
    color: #94a3b8;
    font-size: 0.92rem;
    margin: 0 0 1.2rem 0;
}

/* DATAFRAME */
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.06);
}

/* EMPTY STATE */
.empty {
    text-align: center;
    padding: 3.5rem 2rem;
    background: linear-gradient(180deg, rgba(19, 26, 46, 0.5), rgba(15, 21, 38, 0.3));
    border: 1px dashed rgba(255, 255, 255, 0.1);
    border-radius: 16px;
    margin: 1rem 0;
}
.empty-icon {
    font-size: 3rem;
    margin-bottom: 1rem;
    opacity: 0.6;
}
.empty-title {
    color: #cbd5e1;
    font-size: 1.15rem;
    font-weight: 600;
    margin-bottom: 0.4rem;
}
.empty-text {
    color: #64748b;
    font-size: 0.92rem;
}

/* FORM INPUTS */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] > div > div {
    background: rgba(255, 255, 255, 0.03) !important;
    border-radius: 8px !important;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
#  SESSION STATE
# ════════════════════════════════════════════════════════════

def init_state():
    defaults = {
        "chain"             : None,        # ArcisBlockchain instance
        "validation_before" : None,        # cached pre-tamper validation
        "validation_after"  : None,        # post-tamper validation
        "tampered_index"    : None,
        "original_amount"   : None,
        "tampered_amount"   : None,
        "manual_txns"       : [],          # building list in manual mode
        "build_mode"        : None,        # "auto" | "manual"
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ════════════════════════════════════════════════════════════
#  HELPERS
# ════════════════════════════════════════════════════════════

def has_chain():
    return st.session_state.chain is not None and len(st.session_state.chain.chain) > 1

def reset_all():
    st.session_state.chain             = None
    st.session_state.validation_before = None
    st.session_state.validation_after  = None
    st.session_state.tampered_index    = None
    st.session_state.original_amount   = None
    st.session_state.tampered_amount   = None
    st.session_state.manual_txns       = []
    st.session_state.build_mode        = None

def build_chain_from_transactions(transactions):
    chain = ArcisBlockchain()
    for txn in transactions:
        chain.add_block(txn)
    st.session_state.chain             = chain
    st.session_state.validation_before = chain.is_chain_valid()
    st.session_state.validation_after  = None
    st.session_state.tampered_index    = None
    st.session_state.original_amount   = None
    st.session_state.tampered_amount   = None


# ════════════════════════════════════════════════════════════
#  HERO
# ════════════════════════════════════════════════════════════

st.markdown("""
<div class="hero">
  <div class="hero-eyebrow">CPS6007 · Project Meridian</div>
  <h1 class="hero-title">Arcis Financial <span class="accent">Cryptographic Ledger</span></h1>
  <p class="hero-sub">
    A working blockchain audit trail demonstrating tamper-evident financial records.
    Every transaction is hashed with SHA-256, cryptographically chained to the
    previous block, and instantly auditable across European jurisdictions.
  </p>
  <div class="hero-meta">
    <span class="hero-tag">SHA-256</span>
    <span class="hero-tag">Immutable Ledger</span>
    <span class="hero-tag">Tamper Detection</span>
    <span class="hero-tag">Regulatory Audit Trail</span>
    <span class="hero-tag">10 EU Jurisdictions</span>
  </div>
</div>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
#  SIDEBAR
# ════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
      <div class="brand-mark">A</div>
      <div>
        <div class="brand-name">Arcis Ledger</div>
        <div class="brand-sub">v1.0 · Trust at Scale</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-label">Build Blockchain</div>', unsafe_allow_html=True)

    if st.button("⚡ Auto-Generate (10 txns)", use_container_width=True, type="primary"):
        transactions = generate_automatic_transactions()
        build_chain_from_transactions(transactions)
        st.session_state.build_mode = "auto"
        st.success("Blockchain built with 10 automatic transactions.")
        st.rerun()

    if st.button("✍️ Start Manual Entry", use_container_width=True):
        # Just initialise an empty chain + clear manual list
        st.session_state.chain             = ArcisBlockchain()
        st.session_state.validation_before = []
        st.session_state.validation_after  = None
        st.session_state.tampered_index    = None
        st.session_state.original_amount   = None
        st.session_state.tampered_amount   = None
        st.session_state.manual_txns       = []
        st.session_state.build_mode        = "manual"
        st.info("Use the **Add Transactions** tab to enter your own.")
        st.rerun()

    st.markdown('<div class="sidebar-section-label">Session</div>', unsafe_allow_html=True)
    if st.button("🗑️ Reset Everything", use_container_width=True):
        reset_all()
        st.rerun()

    st.markdown('<div class="sidebar-section-label">About</div>', unsafe_allow_html=True)
    st.markdown("""
<div style="color:#94a3b8; font-size:0.86rem; line-height:1.55;">
This artefact addresses <strong style="color:#cbd5e1;">Trust & Transparency at Scale</strong> for
the Arcis Financial platform. Each block stores a financial transaction, a SHA-256
hash, and a link to the previous block — making any tampering instantly visible.
</div>

<div style="margin-top:1rem; font-size:0.78rem; color:#64748b;">
CPS6007 — Advanced Topics in CS<br/>
St Mary's University, Twickenham
</div>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
#  EMPTY STATE
# ════════════════════════════════════════════════════════════

if st.session_state.chain is None:
    st.markdown("""
    <div class="empty">
      <div class="empty-icon">🔐</div>
      <div class="empty-title">No blockchain initialised yet</div>
      <div class="empty-text">
        Use the sidebar to <strong style="color:#00d9ff;">auto-generate</strong> 10 transactions
        or <strong style="color:#00d9ff;">manually enter</strong> your own.
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Concept cards while empty
    c1, c2, c3 = st.columns(3)
    concepts = [
        ("Genesis Block",   "The first block. Anchors the chain. previous_hash = 0000.", "🌱"),
        ("SHA-256 Hashing", "Each block has a unique 256-bit fingerprint — same algorithm Bitcoin uses.", "🔑"),
        ("Tamper Detection","If a block is altered, its stored hash no longer matches the recalculated hash.", "🛡️"),
    ]
    for col, (title, desc, icon) in zip([c1, c2, c3], concepts):
        with col:
            st.markdown(f"""
            <div class="card" style="text-align:center;">
              <div style="font-size:2rem; margin-bottom:0.5rem;">{icon}</div>
              <div style="font-weight:700; color:#f1f5f9; margin-bottom:0.4rem;">{title}</div>
              <div style="color:#94a3b8; font-size:0.88rem; line-height:1.5;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.stop()


# ════════════════════════════════════════════════════════════
#  TABS
# ════════════════════════════════════════════════════════════

tab_dashboard, tab_explorer, tab_add, tab_tamper, tab_viz, tab_audit = st.tabs([
    "🎯 Dashboard",
    "🧱 Block Explorer",
    "✍️ Add Transactions",
    "⚠️ Tamper Simulator",
    "📊 Visualisations",
    "📜 Audit Trail",
])


# ──────────────────────────────────────────────
#  TAB 1: DASHBOARD
# ──────────────────────────────────────────────

with tab_dashboard:
    chain = st.session_state.chain
    n_blocks = len(chain.chain)
    n_txns   = n_blocks - 1
    total_value = sum(b.transaction.get('amount', 0) for b in chain.chain[1:])

    # current validation
    current_validation = chain.is_chain_valid()
    all_valid = all(v[1] for v in current_validation) if current_validation else True
    invalid_count = sum(1 for v in current_validation if not v[1])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Total Blocks</div>
          <div class="metric-value metric-accent">{n_blocks}</div>
          <div class="metric-sub">1 genesis + {n_txns} txn</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Total Value Stored</div>
          <div class="metric-value">€{total_value:,.0f}</div>
          <div class="metric-sub">across all transactions</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        if all_valid:
            st.markdown(f"""
            <div class="metric-card">
              <div class="metric-label">Chain Integrity</div>
              <div class="metric-value metric-success">VALID</div>
              <div class="metric-sub">all blocks verified</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="metric-card">
              <div class="metric-label">Chain Integrity</div>
              <div class="metric-value metric-danger">COMPROMISED</div>
              <div class="metric-sub">{invalid_count} tampered block{'s' if invalid_count != 1 else ''}</div>
            </div>
            """, unsafe_allow_html=True)
    with c4:
        jurisdictions = {b.transaction.get('jurisdiction', '') for b in chain.chain[1:]}
        st.markdown(f"""
        <div class="metric-card">
          <div class="metric-label">Jurisdictions</div>
          <div class="metric-value metric-accent">{len(jurisdictions)}</div>
          <div class="metric-sub">European regions</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:1.4rem;'></div>", unsafe_allow_html=True)

    if n_txns == 0:
        st.markdown("""
        <div class="info-panel">
          Genesis block created. Head to <strong>Add Transactions</strong> to start
          building the chain manually.
        </div>
        """, unsafe_allow_html=True)
    else:
        # Mini chain flow visual
        st.markdown('<div class="section-h">Chain Flow</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Every block points back to the previous one via its hash.</div>',
                    unsafe_allow_html=True)

        # Build interactive plotly chain visualisation
        validation_map = {idx: ok for idx, ok, _ in current_validation}

        fig = go.Figure()

        n = n_blocks
        max_show = min(n, 12)  # show first 12 cleanly
        x_step = 1.0
        y = 0
        box_w = 0.78
        box_h = 0.55

        for i, block in enumerate(chain.chain[:max_show]):
            x = i * x_step
            if i == 0:
                fill_top, fill_bot, edge = "rgba(16,185,129,0.85)", "rgba(16,185,129,0.55)", "#10b981"
                label = "GENESIS"
            elif validation_map.get(i, True):
                fill_top, fill_bot, edge = "rgba(0,217,255,0.55)", "rgba(0,153,204,0.35)", "#00d9ff"
                label = f"#{block.index}"
            else:
                fill_top, fill_bot, edge = "rgba(239,68,68,0.55)", "rgba(185,28,28,0.35)", "#ef4444"
                label = f"#{block.index}"

            # Block rectangle
            fig.add_shape(
                type="rect",
                x0=x - box_w/2, x1=x + box_w/2,
                y0=y - box_h/2, y1=y + box_h/2,
                line=dict(color=edge, width=2),
                fillcolor=fill_bot,
            )
            # Inner label
            t = block.transaction
            inner = "GENESIS" if i == 0 else f"€{t.get('amount',0):,.0f}"
            fig.add_annotation(
                x=x, y=y+0.08,
                text=f"<b>{label}</b>",
                showarrow=False, font=dict(color="#f1f5f9", size=13),
            )
            fig.add_annotation(
                x=x, y=y-0.05,
                text=inner,
                showarrow=False, font=dict(color="#cbd5e1", size=10),
            )
            fig.add_annotation(
                x=x, y=y-0.18,
                text=f"<span style='font-family:monospace'>{block.hash[:8]}…</span>",
                showarrow=False, font=dict(color="#94a3b8", size=9),
            )

            # Arrow to next
            if i < max_show - 1:
                fig.add_annotation(
                    x=x + box_w/2 + 0.12, y=y,
                    ax=x + x_step - box_w/2 - 0.05, ay=y,
                    xref="x", yref="y", axref="x", ayref="y",
                    showarrow=True, arrowhead=2, arrowsize=1.4,
                    arrowwidth=2, arrowcolor="#475569"
                )

        if n > max_show:
            fig.add_annotation(
                x=max_show * x_step - 0.2, y=y,
                text=f"… +{n - max_show} more",
                showarrow=False, font=dict(color="#64748b", size=11)
            )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(visible=False, range=[-0.7, max_show * x_step - 0.3]),
            yaxis=dict(visible=False, range=[-0.6, 0.6]),
            height=180,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        # Validation strip
        c1, c2 = st.columns([1, 1])
        with c1:
            if all_valid:
                st.markdown("""
                <div class="success-panel">
                  ✓ <strong>All blocks verified.</strong> Each stored hash matches
                  its recalculated SHA-256 hash, and every previous_hash linkage is intact.
                </div>
                """, unsafe_allow_html=True)
            else:
                bad = ", ".join(f"#{idx}" for idx, ok, _ in current_validation if not ok)
                st.markdown(f"""
                <div class="danger-panel">
                  ✗ <strong>Chain compromised.</strong> Tampering detected at block(s): {bad}.
                  See the <strong>Tamper Simulator</strong> tab for details.
                </div>
                """, unsafe_allow_html=True)

        with c2:
            mode_label = "Automatic mode" if st.session_state.build_mode == "auto" else "Manual mode"
            st.markdown(f"""
            <div class="info-panel">
              <strong>{mode_label}</strong> · {n_txns} transaction(s) recorded ·
              SHA-256 hashing · {len(jurisdictions)} jurisdictions involved.
            </div>
            """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
#  TAB 2: BLOCK EXPLORER
# ──────────────────────────────────────────────

with tab_explorer:
    chain = st.session_state.chain

    st.markdown('<div class="section-h">Block Explorer</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Inspect every block on the chain — sender, receiver, amounts, and the full SHA-256 hash chain.</div>',
                unsafe_allow_html=True)

    if len(chain.chain) <= 1:
        st.markdown("""
        <div class="info-panel">
          Only the genesis block exists. Use <strong>Add Transactions</strong> or
          the sidebar's <strong>Auto-Generate</strong> button to populate the chain.
        </div>
        """, unsafe_allow_html=True)

    current_validation = chain.is_chain_valid()
    validation_map = {idx: (ok, reason) for idx, ok, reason in current_validation}

    for block in chain.chain:
        if block.index == 0:
            badge_html = '<span class="block-badge badge-genesis">Genesis</span>'
            card_cls   = "card card-genesis"
        else:
            ok, _ = validation_map.get(block.index, (True, "Valid"))
            if ok:
                badge_html = '<span class="block-badge badge-valid">Valid</span>'
                card_cls   = "card card-valid"
            else:
                badge_html = '<span class="block-badge badge-tampered">Tampered</span>'
                card_cls   = "card card-tampered"

        t = block.transaction

        if block.index == 0:
            cells_html = f"""
            <div class="block-row">
              <div class="block-cell"><span class="cell-label">Type</span><span class="cell-value">System Initialisation</span></div>
              <div class="block-cell"><span class="cell-label">Note</span><span class="cell-value">Ledger Initialised</span></div>
              <div class="block-cell"><span class="cell-label">Jurisdiction</span><span class="cell-value">EU</span></div>
            </div>
            """
        else:
            cells_html = f"""
            <div class="block-row">
              <div class="block-cell"><span class="cell-label">Transaction ID</span><span class="cell-value">{t.get('transaction_id','—')}</span></div>
              <div class="block-cell"><span class="cell-label">Sender</span><span class="cell-value">{t.get('sender','—')}</span></div>
              <div class="block-cell"><span class="cell-label">Receiver</span><span class="cell-value">{t.get('receiver','—')}</span></div>
              <div class="block-cell"><span class="cell-label">Amount</span><span class="cell-value">{t.get('currency','EUR')} {t.get('amount',0):,.2f}</span></div>
              <div class="block-cell"><span class="cell-label">Jurisdiction</span><span class="cell-value">{t.get('jurisdiction','—')}</span></div>
              <div class="block-cell"><span class="cell-label">Type</span><span class="cell-value">{t.get('type','—')}</span></div>
            </div>
            """

        # Hash display - if tampered, show recalculated alongside
        ok_now, _ = validation_map.get(block.index, (True, "Valid"))
        recalc = block.calculate_hash()

        if not ok_now and block.index != 0:
            hash_html = f"""
            <div class="hash-row">
              <div class="hash-line"><span class="hash-key">timestamp</span><span class="hash-val">{block.timestamp}</span></div>
              <div class="hash-line"><span class="hash-key">prev_hash</span><span class="hash-val">{block.previous_hash}</span></div>
              <div class="hash-line"><span class="hash-key">stored   </span><span class="hash-val">{block.hash}</span></div>
              <div class="hash-line"><span class="hash-key">recalc'd </span><span class="hash-val-tampered">{recalc}</span></div>
              <div class="hash-line" style="margin-top:0.4rem; color:#f87171;">⚠ stored hash ≠ recalculated hash → tampering detected</div>
            </div>
            """
        else:
            hash_html = f"""
            <div class="hash-row">
              <div class="hash-line"><span class="hash-key">timestamp</span><span class="hash-val">{block.timestamp}</span></div>
              <div class="hash-line"><span class="hash-key">prev_hash</span><span class="hash-val">{block.previous_hash}</span></div>
              <div class="hash-line"><span class="hash-key">hash     </span><span class="hash-val">{block.hash}</span></div>
            </div>
            """

        st.markdown(f"""
        <div class="{card_cls}">
          <div class="block-head">
            <div class="block-num">Block #{block.index:02d}</div>
            {badge_html}
          </div>
          {cells_html}
          {hash_html}
        </div>
        """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
#  TAB 3: ADD TRANSACTIONS (Manual mode)
# ──────────────────────────────────────────────

with tab_add:
    st.markdown('<div class="section-h">Add a Transaction</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Each transaction becomes a new immutable block, cryptographically chained to the previous one.</div>',
                unsafe_allow_html=True)

    chain = st.session_state.chain
    n_txns_so_far = len(chain.chain) - 1

    if n_txns_so_far >= 10:
        st.markdown("""
        <div class="warn-panel">
          Maximum of 10 transactions reached (matching the original CLI program).
          Reset to add more.
        </div>
        """, unsafe_allow_html=True)
    else:
        with st.form("add_txn_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                sender = st.text_input(
                    "Sender",
                    placeholder="e.g. John_Smith",
                    help="No spaces — use underscores."
                )
                amount = st.number_input(
                    "Amount",
                    min_value=0.01, value=1500.00, step=10.0, format="%.2f"
                )
                jurisdiction = st.text_input(
                    "Jurisdiction",
                    placeholder="e.g. Germany"
                )
            with c2:
                receiver = st.text_input(
                    "Receiver",
                    placeholder="e.g. Merchant_Amazon",
                    help="No spaces — use underscores."
                )
                currency = st.selectbox(
                    "Currency",
                    ["EUR", "GBP", "USD", "CHF", "SEK", "PLN"],
                    index=0
                )
                txn_type = st.selectbox(
                    "Transaction Type",
                    [
                        "Cross-Border Payment",
                        "Digital Wallet Transfer",
                        "Micro-Lending",
                        "Investment Portfolio",
                        "Insurance Premium",
                        "CBDC Transfer",
                        "Current Account",
                    ],
                )

            submit = st.form_submit_button("➕ Add Block to Chain", type="primary", use_container_width=True)

            if submit:
                # Validate
                errs = []
                if not sender.strip()       : errs.append("Sender cannot be empty.")
                elif " " in sender          : errs.append("Sender cannot contain spaces — use underscore.")
                if not receiver.strip()     : errs.append("Receiver cannot be empty.")
                elif " " in receiver        : errs.append("Receiver cannot contain spaces — use underscore.")
                if not jurisdiction.strip() : errs.append("Jurisdiction cannot be empty.")
                if amount <= 0              : errs.append("Amount must be greater than zero.")

                if errs:
                    for e in errs:
                        st.error(e)
                else:
                    next_idx = len(chain.chain)        # genesis is 0 → first txn block is 1
                    txn_id   = f"TXN-ARCIS-2031-{str(next_idx).zfill(4)}"
                    txn = {
                        "transaction_id" : txn_id,
                        "sender"         : sender.strip(),
                        "receiver"       : receiver.strip(),
                        "amount"         : round(float(amount), 2),
                        "currency"       : currency,
                        "jurisdiction"   : jurisdiction.strip(),
                        "type"           : txn_type,
                        "regulatory_flag": "COMPLIANT",
                        "note"           : f"Manual entry - Transaction {next_idx}"
                    }
                    chain.add_block(txn)
                    # refresh validation snapshot
                    st.session_state.validation_before = chain.is_chain_valid()
                    # if a previous tampering exists, clear it (chain is now extended)
                    st.session_state.validation_after  = None
                    st.session_state.tampered_index    = None
                    st.success(f"Block #{next_idx} added — {txn_id}")
                    st.rerun()

    # Quick view of what's already added
    st.markdown('<div class="section-h" style="margin-top:1.5rem;">Transactions on Chain</div>', unsafe_allow_html=True)
    if n_txns_so_far == 0:
        st.markdown("""
        <div class="info-panel">No transactions yet — fill the form above and submit to create the first block.</div>
        """, unsafe_allow_html=True)
    else:
        rows = []
        for b in chain.chain[1:]:
            t = b.transaction
            rows.append({
                "Block": f"#{b.index:02d}",
                "Txn ID": t.get('transaction_id'),
                "Sender": t.get('sender'),
                "Receiver": t.get('receiver'),
                "Amount": f"{t.get('currency','EUR')} {t.get('amount',0):,.2f}",
                "Jurisdiction": t.get('jurisdiction'),
                "Type": t.get('type'),
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


# ──────────────────────────────────────────────
#  TAB 4: TAMPER SIMULATOR
# ──────────────────────────────────────────────

with tab_tamper:
    chain = st.session_state.chain
    total_blocks = len(chain.chain) - 1   # excluding genesis

    st.markdown('<div class="section-h">Tampering Attack Simulation</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Simulate an attacker secretly altering a recorded transaction. Watch SHA-256 catch it instantly.</div>',
                unsafe_allow_html=True)

    if total_blocks < 1:
        st.markdown("""
        <div class="info-panel">
          You need at least one transaction block before you can tamper.
          Generate transactions or add one manually first.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="warn-panel">
          <strong>How this works:</strong> the attacker changes the amount field of an existing block
          but cannot recompute its SHA-256 hash (that would change the linkage to every following block).
          When we re-run validation, the stored hash no longer matches the recalculated one — tampering detected.
        </div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns([1, 1])
        with c1:
            tamper_idx = st.selectbox(
                "Block to tamper (Genesis is excluded)",
                list(range(1, total_blocks + 1)),
                format_func=lambda i: (
                    f"Block #{i:02d}  ·  "
                    f"{chain.chain[i].transaction.get('currency','EUR')} "
                    f"{chain.chain[i].transaction.get('amount',0):,.2f}  ·  "
                    f"{chain.chain[i].transaction.get('jurisdiction','—')}"
                ),
            )
        with c2:
            new_amount = st.number_input(
                "Fake amount to inject",
                min_value=0.01, value=999999.99, step=1000.0, format="%.2f",
            )

        b1, b2, b3 = st.columns([1, 1, 1])
        with b1:
            if st.button("⚠️ Apply Tampering", type="primary", use_container_width=True):
                original = chain.chain[tamper_idx].transaction['amount']
                # Apply tampering — do NOT update the hash (real attack scenario)
                chain.chain[tamper_idx].transaction['amount'] = round(float(new_amount), 2)
                st.session_state.tampered_index  = tamper_idx
                st.session_state.original_amount = original
                st.session_state.tampered_amount = round(float(new_amount), 2)
                st.session_state.validation_after = chain.is_chain_valid()
                st.rerun()
        with b2:
            if st.button("🎯 Auto-Tamper Block #3", use_container_width=True):
                idx = min(3, len(chain.chain) - 1)
                if idx >= 1:
                    original = chain.chain[idx].transaction['amount']
                    chain.chain[idx].transaction['amount'] = 999999.99
                    st.session_state.tampered_index  = idx
                    st.session_state.original_amount = original
                    st.session_state.tampered_amount = 999999.99
                    st.session_state.validation_after = chain.is_chain_valid()
                    st.rerun()
        with b3:
            if st.button("↩️ Restore Tampered Block", use_container_width=True,
                         disabled=st.session_state.tampered_index is None):
                idx = st.session_state.tampered_index
                if idx is not None and st.session_state.original_amount is not None:
                    chain.chain[idx].transaction['amount'] = st.session_state.original_amount
                    st.session_state.tampered_index   = None
                    st.session_state.original_amount  = None
                    st.session_state.tampered_amount  = None
                    st.session_state.validation_after = None
                    st.rerun()

        # Show result if tampered
        if st.session_state.tampered_index is not None:
            idx          = st.session_state.tampered_index
            tampered_blk = chain.chain[idx]
            stored       = tampered_blk.hash
            recalc       = tampered_blk.calculate_hash()
            match        = stored == recalc

            st.markdown("<div style='height:1.2rem;'></div>", unsafe_allow_html=True)

            if match:
                st.markdown("""
                <div class="success-panel">
                  ✓ Block restored. Hashes match again.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="danger-panel">
                  ✗ <strong>TAMPERING DETECTED on Block #{idx}.</strong>
                  Original amount was
                  <code>EUR {st.session_state.original_amount:,.2f}</code>;
                  attacker tried to substitute
                  <code>EUR {st.session_state.tampered_amount:,.2f}</code>.
                  The stored SHA-256 hash no longer matches the recalculated one — instant detection.
                </div>
                """, unsafe_allow_html=True)

            # Hash comparison panel
            st.markdown('<div class="section-h" style="margin-top:1rem;">Hash Comparison — Block #{}</div>'.format(idx),
                        unsafe_allow_html=True)

            comp = pd.DataFrame({
                "Property": ["Block Index", "Stored Hash", "Recalculated Hash", "Do they match?"],
                "Value": [
                    str(idx),
                    stored,
                    recalc,
                    "✓ YES — VALID" if match else "✗ NO — TAMPERED",
                ],
            })
            st.dataframe(comp, use_container_width=True, hide_index=True)


# ──────────────────────────────────────────────
#  TAB 5: VISUALISATIONS
# ──────────────────────────────────────────────

with tab_viz:
    chain = st.session_state.chain
    n_txns = len(chain.chain) - 1

    st.markdown('<div class="section-h">Visualisations</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Interactive Plotly versions of the four matplotlib charts from the original program.</div>',
                unsafe_allow_html=True)

    if n_txns == 0:
        st.markdown("""
        <div class="info-panel">No transactions yet — add at least one to see charts.</div>
        """, unsafe_allow_html=True)
    else:
        # ── Chart 1: Transaction Amounts by jurisdiction ──
        st.markdown('<div class="section-h" style="font-size:1.1rem; margin-top:0.7rem;">Transaction Amounts on Chain</div>', unsafe_allow_html=True)

        labels   = [f"#{b.index} · {b.transaction.get('jurisdiction','')[:7]}" for b in chain.chain[1:]]
        amounts  = [b.transaction.get('amount', 0) for b in chain.chain[1:]]
        types_   = [b.transaction.get('type', '') for b in chain.chain[1:]]

        validation_map = {idx: ok for idx, ok, _ in chain.is_chain_valid()}
        bar_colors = ["#ef4444" if not validation_map.get(b.index, True) else "#00d9ff"
                      for b in chain.chain[1:]]

        fig1 = go.Figure(go.Bar(
            x=labels, y=amounts,
            marker=dict(color=bar_colors, line=dict(color="#0a0e1a", width=1)),
            text=[f"€{a:,.0f}" for a in amounts],
            textposition="outside",
            textfont=dict(color="#e2e8f0", size=11),
            hovertemplate="<b>%{x}</b><br>Amount: €%{y:,.2f}<br>Type: %{customdata}<extra></extra>",
            customdata=types_,
        ))
        fig1.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(title="", showgrid=False, tickangle=-30),
            yaxis=dict(title="Amount (EUR)", gridcolor="rgba(255,255,255,0.06)"),
            margin=dict(l=10, r=10, t=20, b=10),
            height=380,
            showlegend=False,
        )
        st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar": False})

        # ── Chart 2: Tamper Detection Before/After ──
        if st.session_state.validation_before and st.session_state.validation_after:
            st.markdown('<div class="section-h" style="font-size:1.1rem; margin-top:1rem;">Tamper Detection — Before vs After</div>', unsafe_allow_html=True)

            vb = st.session_state.validation_before
            va = st.session_state.validation_after
            x_lab = [f"#{i+1}" for i in range(len(va))]
            before_y = [1 if v[1] else 0 for v in vb]
            after_y  = [1 if v[1] else 0 for v in va]

            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                x=x_lab, y=before_y, name="Before Tampering",
                marker=dict(color="#10b981"),
                text=["✓ VALID" if v else "✗ FAIL" for v in before_y],
                textposition="outside", textfont=dict(color="#a7f3d0", size=10),
            ))
            fig2.add_trace(go.Bar(
                x=x_lab, y=after_y, name="After Tampering",
                marker=dict(color="#ef4444"),
                text=["✓ VALID" if v else "✗ FAIL" for v in after_y],
                textposition="outside", textfont=dict(color="#fecaca", size=10),
            ))
            fig2.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                barmode="group",
                xaxis=dict(title="Block", showgrid=False),
                yaxis=dict(
                    title="", tickvals=[0, 1], ticktext=["INVALID", "VALID"],
                    range=[0, 1.4], gridcolor="rgba(255,255,255,0.06)"
                ),
                legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#cbd5e1")),
                margin=dict(l=10, r=10, t=20, b=10),
                height=380,
            )
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
        else:
            st.markdown("""
            <div class="info-panel" style="margin-top:1rem;">
              Run a tampering attack from the <strong>Tamper Simulator</strong> tab to see the
              before/after comparison chart.
            </div>
            """, unsafe_allow_html=True)

        # ── Chart 3: Transaction Type distribution (pie) ──
        st.markdown('<div class="section-h" style="font-size:1.1rem; margin-top:1rem;">Transactions by Type</div>', unsafe_allow_html=True)

        type_counts = pd.Series(types_).value_counts().reset_index()
        type_counts.columns = ['Type', 'Count']

        fig3 = px.pie(
            type_counts, names='Type', values='Count', hole=0.55,
            color_discrete_sequence=["#00d9ff", "#b794f6", "#10b981", "#f59e0b",
                                     "#ef4444", "#3b82f6", "#ec4899", "#14b8a6"],
        )
        fig3.update_traces(
            textposition='outside',
            textinfo='label+percent',
            textfont=dict(color="#e2e8f0", size=11),
            marker=dict(line=dict(color="#0a0e1a", width=2)),
        )
        fig3.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=20, b=10),
            height=380,
            showlegend=False,
        )
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

        # ── Chart 4: Hash comparison (only if tampered) ──
        if st.session_state.tampered_index is not None:
            idx = st.session_state.tampered_index
            tampered_blk = chain.chain[idx]
            stored = tampered_blk.hash
            recalc = tampered_blk.calculate_hash()

            st.markdown(f'<div class="section-h" style="font-size:1.1rem; margin-top:1rem;">SHA-256 Hash Comparison — Block #{idx}</div>', unsafe_allow_html=True)

            comp_df = pd.DataFrame({
                "Property": ["Block Index", "Stored Hash", "Recalculated Hash", "Do They Match?"],
                "Value": [
                    str(idx),
                    stored,
                    recalc,
                    "NO — TAMPERING DETECTED" if stored != recalc else "YES — VALID",
                ],
            })

            fig4 = go.Figure(data=[go.Table(
                header=dict(
                    values=["<b>Property</b>", "<b>Value</b>"],
                    fill_color="#1e2a4a",
                    font=dict(color="#f1f5f9", size=12),
                    align="left", height=36,
                ),
                cells=dict(
                    values=[comp_df['Property'], comp_df['Value']],
                    fill_color=[
                        ["#131a2e"] * 4,
                        ["#131a2e", "rgba(16,185,129,0.12)",
                         "rgba(239,68,68,0.12)", "rgba(239,68,68,0.18)"],
                    ],
                    font=dict(
                        color=["#cbd5e1",
                               ["#cbd5e1", "#a7f3d0", "#fecaca", "#f87171"]],
                        size=11, family="JetBrains Mono"
                    ),
                    align="left", height=32,
                )
            )])
            fig4.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=10, b=10),
                height=200,
            )
            st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})


# ──────────────────────────────────────────────
#  TAB 6: AUDIT TRAIL
# ──────────────────────────────────────────────

with tab_audit:
    chain = st.session_state.chain

    st.markdown('<div class="section-h">Regulatory Audit Trail</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Full ledger export showing every block, its transaction details, and current integrity status. Download as CSV for regulators.</div>',
                unsafe_allow_html=True)

    rows = build_audit_trail_rows(chain)
    df = pd.DataFrame(rows)

    if len(df) <= 1:
        st.markdown("""
        <div class="info-panel">Only the genesis block is on the chain. Add transactions to populate the audit trail.</div>
        """, unsafe_allow_html=True)
    else:
        # Summary
        compromised = (df['Integrity_Status'] == 'TAMPERED').sum()
        if compromised:
            st.markdown(f"""
            <div class="danger-panel">
              ⚠ Audit detects <strong>{compromised} compromised block{'s' if compromised != 1 else ''}</strong>
              in this trail. See the Integrity_Status column.
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="success-panel">
              ✓ All blocks pass integrity checks. Trail is regulator-ready.
            </div>
            """, unsafe_allow_html=True)

    # Truncate hash columns for display, keep full ones for CSV
    display_df = df.copy()
    if not display_df.empty:
        display_df['Block_Hash']    = display_df['Block_Hash'].apply(lambda h: h[:24] + "…" if len(str(h)) > 24 else h)
        display_df['Previous_Hash'] = display_df['Previous_Hash'].apply(lambda h: h[:24] + "…" if len(str(h)) > 24 else h)

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # Download buttons
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False)
    st.download_button(
        label="⬇ Download Full Audit Trail (CSV)",
        data=csv_buf.getvalue(),
        file_name="arcis_audit_trail.csv",
        mime="text/csv",
        type="primary",
        use_container_width=False,
    )

# Footer
st.markdown("""
<div style="margin-top:2.5rem; padding-top:1.2rem; border-top:1px solid rgba(255,255,255,0.06);
            text-align:center; color:#64748b; font-size:0.82rem;">
  Arcis Financial Cryptographic Ledger · CPS6007 Software Artefact ·
  SHA-256 hashing · Built on Streamlit
</div>
""", unsafe_allow_html=True)
