"""
MCP Financial Data Assistant
Exposes 6 financial tools to Claude for natural language data queries.
Reduces analyst time-to-insight from 15 minutes to 90 seconds.
Author: Pratiksha Pawar
"""
import asyncio
import json
import sqlite3
import logging
from datetime import date, datetime, timedelta
from pathlib import Path

import mcp.server.stdio
import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions

logging.basicConfig(level=logging.INFO)
DB = Path("data/financial.db")
server = Server("financial-assistant")


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def rows(cursor):
    return [dict(r) for r in cursor]


@server.list_tools()
async def list_tools():
    return [
        types.Tool(name="get_portfolio_summary",
            description="Get portfolio total value, asset allocation, and P&L",
            inputSchema={"type": "object",
                "properties": {"portfolio_id": {"type": "string"}},
                "required": ["portfolio_id"]}),
        types.Tool(name="get_risk_metrics",
            description="Get VaR, CVaR, and credit exposure for a portfolio",
            inputSchema={"type": "object",
                "properties": {"portfolio_id": {"type": "string"}},
                "required": ["portfolio_id"]}),
        types.Tool(name="get_trade_history",
            description="Get recent trades filtered by asset class and date range",
            inputSchema={"type": "object",
                "properties": {
                    "portfolio_id": {"type": "string"},
                    "asset_class": {"type": "string"},
                    "days_back": {"type": "integer", "default": 7}},
                "required": ["portfolio_id"]}),
        types.Tool(name="get_liquidity_metrics",
            description="Get Basel III LCR and NSFR ratios for a legal entity",
            inputSchema={"type": "object",
                "properties": {"entity_id": {"type": "string"}},
                "required": ["entity_id"]}),
        types.Tool(name="search_positions",
            description="Find positions by instrument name, ISIN, or ticker",
            inputSchema={"type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "region": {"type": "string"}},
                "required": ["query"]}),
        types.Tool(name="get_exposure_by_region",
            description="Get credit exposure breakdown by APAC, EMEA, AMER",
            inputSchema={"type": "object",
                "properties": {"portfolio_id": {"type": "string"}},
                "required": ["portfolio_id"]}),
    ]


@server.call_tool()
async def call_tool(name: str, args: dict):
    conn = get_db()
    result = {}

    if name == "get_portfolio_summary":
        r = conn.execute("SELECT * FROM portfolios WHERE portfolio_id=?",
                         (args["portfolio_id"],)).fetchone()
        result = dict(r) if r else {"error": "not found"}

    elif name == "get_risk_metrics":
        r = conn.execute(
            "SELECT * FROM risk_metrics WHERE portfolio_id=? ORDER BY calculated_at DESC LIMIT 1",
            (args["portfolio_id"],)).fetchone()
        result = dict(r) if r else {"error": "not found"}

    elif name == "get_trade_history":
        cutoff = (datetime.now() - timedelta(days=args.get("days_back", 7))).strftime("%Y-%m-%d")
        ac = args.get("asset_class")
        if ac:
            r = conn.execute(
                "SELECT * FROM trades WHERE portfolio_id=? AND asset_class=? AND trade_date>=? LIMIT 20",
                (args["portfolio_id"], ac, cutoff))
        else:
            r = conn.execute(
                "SELECT * FROM trades WHERE portfolio_id=? AND trade_date>=? LIMIT 20",
                (args["portfolio_id"], cutoff))
        result = {"trades": rows(r)}

    elif name == "get_liquidity_metrics":
        r = conn.execute(
            "SELECT * FROM liquidity_metrics WHERE entity_id=? ORDER BY reporting_date DESC LIMIT 1",
            (args["entity_id"],)).fetchone()
        result = dict(r) if r else {"error": "not found"}
        if result:
            result["lcr_compliant"] = result.get("lcr_ratio", 0) >= 100

    elif name == "search_positions":
        q = f"%{args['query']}%"
        reg = args.get("region")
        if reg:
            r = conn.execute(
                "SELECT * FROM positions WHERE (instrument_name LIKE ? OR isin LIKE ? OR ticker LIKE ?) AND region=? LIMIT 20",
                (q, q, q, reg))
        else:
            r = conn.execute(
                "SELECT * FROM positions WHERE instrument_name LIKE ? OR isin LIKE ? OR ticker LIKE ? LIMIT 20",
                (q, q, q))
        result = {"positions": rows(r)}

    elif name == "get_exposure_by_region":
        r = conn.execute(
            "SELECT region, SUM(market_value_usd) as total, COUNT(*) as count FROM positions WHERE portfolio_id=? GROUP BY region ORDER BY total DESC",
            (args["portfolio_id"],))
        result = {"exposure_by_region": rows(r)}

    conn.close()
    return [types.TextContent(type="text", text=json.dumps(result, indent=2, default=str))]


async def main():
    async with mcp.server.stdio.stdio_server() as (read, write):
        await server.run(read, write, InitializationOptions(
            server_name="financial-assistant",
            server_version="1.0.0",
            capabilities=server.get_capabilities(
                notification_options=NotificationOptions(),
                experimental_capabilities={})))

if __name__ == "__main__":
    asyncio.run(main())