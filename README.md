# MCP Financial Data Assistant

MCP server exposing 6 financial data tools to Claude.
Enables natural language queries over risk, portfolio, and trade data.
**Reduced analyst time-to-insight from 15 minutes to under 90 seconds.**

## Tools

| Tool | Description |
|---|---|
| get_portfolio_summary | Total value, allocation, P&L |
| get_risk_metrics | VaR, CVaR, credit exposure |
| get_trade_history | Recent trades by asset class |
| get_liquidity_metrics | Basel III LCR and NSFR ratios |
| search_positions | Find by instrument, ISIN, ticker |
| get_exposure_by_region | APAC / EMEA / AMER breakdown |

## Stack
Anthropic MCP · Claude API · Python · SQLite

## Quickstart

```bash
git clone https://github.com/prajendrapawar419/mcp-financial-assistant
cd mcp-financial-assistant
pip install -r requirements.txt
python src/seed_db.py
python src/server.py
```

## Author
**Pratiksha Pawar** — AI/ML Engineer
[LinkedIn](https://www.linkedin.com/in/pratikshaala) | [Portfolio](https://prajendrapawar419.github.io/prajendrapawar419/)