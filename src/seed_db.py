"""
Seed demo SQLite database with realistic financial data.
Run once before starting the MCP server.
"""
import sqlite3
import random
from pathlib import Path
from datetime import date, timedelta

DB = Path("data/financial.db")
DB.parent.mkdir(exist_ok=True)
conn = sqlite3.connect(DB)
c = conn.cursor()

c.executescript("""
DROP TABLE IF EXISTS portfolios;
DROP TABLE IF EXISTS risk_metrics;
DROP TABLE IF EXISTS trades;
DROP TABLE IF EXISTS liquidity_metrics;
DROP TABLE IF EXISTS positions;

CREATE TABLE portfolios (
    portfolio_id TEXT PRIMARY KEY, name TEXT,
    total_value_usd REAL, pnl_daily_usd REAL, pnl_ytd_usd REAL,
    equity_pct REAL, fixed_income_pct REAL, fx_pct REAL,
    commodity_pct REAL, manager TEXT, last_updated TEXT
);
CREATE TABLE risk_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portfolio_id TEXT, var_95_usd REAL, var_99_usd REAL,
    cvar_95_usd REAL, credit_exposure_usd REAL,
    market_risk_usd REAL, calculated_at TEXT
);
CREATE TABLE trades (
    trade_id TEXT PRIMARY KEY, portfolio_id TEXT,
    instrument_name TEXT, isin TEXT, asset_class TEXT,
    direction TEXT, quantity REAL, price REAL,
    notional_usd REAL, region TEXT,
    trade_date TEXT, settlement_date TEXT
);
CREATE TABLE liquidity_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id TEXT, lcr_ratio REAL, nsfr_ratio REAL,
    hqla_usd REAL, net_outflows_30d_usd REAL,
    available_stable_funding_usd REAL,
    required_stable_funding_usd REAL, reporting_date TEXT
);
CREATE TABLE positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portfolio_id TEXT, instrument_name TEXT, isin TEXT,
    ticker TEXT, asset_class TEXT, region TEXT,
    market_value_usd REAL, quantity REAL, currency TEXT
);
""")

portfolios = [
    ("PORT-001", "Global Macro Fund", 2450000000, 1200000, 45000000, 45, 35, 15, 5, "J. Mueller"),
    ("PORT-002", "APAC Credit Fund", 890000000, -200000, 12000000, 20, 65, 10, 5, "A. Chen"),
    ("PORT-003", "EMEA Equity Fund", 1100000000, 800000, 33000000, 80, 10, 8, 2, "S. Patel"),
]
for p in portfolios:
    c.execute("INSERT INTO portfolios VALUES (?,?,?,?,?,?,?,?,?,?,?)", (*p, date.today().isoformat()))

for pid, v95, v99, cv, ce, mr in [
    ("PORT-001", 12500000, 18200000, 15800000, 85000000, 42000000),
    ("PORT-002", 6200000,  9100000,  7800000,  38000000, 21000000),
    ("PORT-003", 9800000,  14400000, 12100000, 55000000, 31000000),
]:
    c.execute("INSERT INTO risk_metrics (portfolio_id,var_95_usd,var_99_usd,cvar_95_usd,credit_exposure_usd,market_risk_usd,calculated_at) VALUES (?,?,?,?,?,?,?)",
              (pid, v95, v99, cv, ce, mr, date.today().isoformat()))

instruments = [
    ("Volkswagen AG", "DE0007664039", "VOW",   "equity",       "EMEA"),
    ("Apple Inc",     "US0378331005", "AAPL",  "equity",       "AMER"),
    ("Toyota Motor",  "JP3633400001", "TM",    "equity",       "APAC"),
    ("Bund 2Y",       "DE0001102580", "DBR2Y", "fixed_income", "EMEA"),
    ("US Treasury 10Y","US912828Z783", "UST10", "fixed_income", "AMER"),
    ("EUR/USD",       "N/A",          "EURUSD","fx",           "EMEA"),
    ("Gold Futures",  "N/A",          "GOLD",  "commodity",    "AMER"),
]
for pid in ["PORT-001", "PORT-002", "PORT-003"]:
    for inst in instruments:
        c.execute("INSERT INTO positions (portfolio_id,instrument_name,isin,ticker,asset_class,region,market_value_usd,quantity,currency) VALUES (?,?,?,?,?,?,?,?,?)",
                  (pid, *inst, random.uniform(1e6,5e7), random.uniform(1000,500000), "USD"))

for i in range(50):
    inst = random.choice(instruments)
    d = (date.today() - timedelta(days=random.randint(0, 14))).isoformat()
    c.execute("INSERT INTO trades VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (
        f"TRD-{i:04d}", random.choice(["PORT-001", "PORT-002", "PORT-003"]),
        inst[0], inst[1], inst[3],
        random.choice(["BUY", "SELL"]),
        random.uniform(1000, 100000), random.uniform(10, 500),
        random.uniform(5e5, 2e7), inst[4], d, d,
    ))

c.execute("INSERT INTO liquidity_metrics VALUES (NULL,?,?,?,?,?,?,?,?)",
          ("ENTITY-DE", 118.5, 112.3, 4.8e9, 4.05e9, 5.6e9, 4.99e9, date.today().isoformat()))

conn.commit()
conn.close()
print(f"Database seeded at {DB}")