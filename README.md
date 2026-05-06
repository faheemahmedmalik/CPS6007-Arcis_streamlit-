# Arcis Financial - Cryptographic Ledger (Web)

A dark-themed Streamlit dashboard built around the original `blockchain.py` artefact for CPS6007 - Trust & Transparency at Scale.

It wraps every step of the original CLI program (chain build, manual entry, tampering simulation, validation, graphs, audit trail) into an interactive web UI.

## Features

- Dashboard with live metrics and interactive chain-flow visualisation
- Block Explorer to inspect every block, its transaction, and full SHA-256 hashes
- Add Transactions through manual entry with the same validation rules as the CLI
- Tamper Simulator to pick any block, inject a fake amount, and watch SHA-256 catch it instantly
- Visualisations using interactive Plotly versions of all four charts from `blockchain.py`
- Audit Trail with full ledger table and CSV download for regulators

The blockchain logic is untouched from the original (`Block`, `ArcisBlockchain`, `generate_automatic_transactions`). It has only been lifted into a clean module (`blockchain_core.py`) and wrapped with a UI.

## Quick Start

1. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Run the app:

   ```
   streamlit run app.py
   ```

Streamlit will open the dashboard automatically at http://localhost:8501.

## How to Use

1. In the sidebar, click either:
   - Auto-Generate (10 txns) for an instant chain with the same 10 transactions across 10 EU jurisdictions as the original program, or
   - Start Manual Entry to open the Add Transactions tab where you fill the form yourself.

2. Browse the Dashboard tab for top-line metrics and the chain flow diagram.

3. Open Block Explorer to drill into each block's transaction details and full hashes.

4. Open Tamper Simulator to:
   - Pick a block from the dropdown
   - Choose a fake amount
   - Hit Apply Tampering to see the SHA-256 mismatch detected immediately
   - Or use Auto-Tamper Block #3 for the original CLI behaviour
   - Restore Tampered Block to undo it

5. Use Visualisations for interactive Plotly versions of the matplotlib charts.

6. Use Audit Trail to view the full ledger and download `arcis_audit_trail.csv`.

## File Structure

```
arcis_streamlit/
├── app.py                  (Streamlit UI - run this)
├── blockchain_core.py      (Block / ArcisBlockchain lifted from blockchain.py)
├── requirements.txt        (streamlit, pandas, plotly)
├── README.md               (this file)
└── .streamlit/
    └── config.toml         (dark theme and colours)
```

## Notes

- `streamlit run app.py` uses port 8501 by default. Change it with `--server.port 8502` if the port is taken.
- The theme is dark by default via `.streamlit/config.toml`. Streamlit will respect it on launch.
- The chain lives only in the current browser session (`st.session_state`). Refresh and rebuild as needed.
- All cryptography (SHA-256 via `hashlib`) is identical to the original CLI version. The UI is the only new addition.

## Academic Context

CPS6007 - Advanced Topics in Computer Science, St Mary's University, Twickenham.
Software Artefact - Challenge 2: Trust & Transparency at Scale (Project Meridian).
