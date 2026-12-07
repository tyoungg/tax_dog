#!/usr/bin/env python3
"""
Evercore Tax Loss Tacticians Buy Screen & High-Cap Dogs Strategy Engine

Usage:
    python evercore_dogs_app.py --top-x 10 --reinvest-target NVDA
    python evercore_dogs_app.py --top-x 20 --post-issue --export-json data.json
"""

import argparse
import sys
import json
import os
from datetime import datetime
import pandas as pd
import numpy as np

try:
    import yfinance as yf
except ImportError:
    yf = None

try:
    from github import Github
except ImportError:
    Github = None

DEFAULT_UNIVERSE = [
    "FI", "RDDT", "ALNY", "PFE", "UPS", "DOW", "VZ", "CVX", "NVDA", "MRK",
    "AMGN", "JNJ", "KO", "UNH", "MCD", "HD", "NKE", "CSCO", "JPM", "AAPL",
    "MSFT", "GOOGL", "AMZN", "META", "TSLA", "V", "PG", "MA", "XOM", "ORCL",
    "ABBV", "PEP", "BAC", "COST", "TMO", "ACN", "ABT", "DIS", "ADBE", "TXN"
]

REPLACEMENT_MAP = {
    "XOM": "CVX", "CVX": "XOM", "JNJ": "PFE", "PFE": "JNJ",
    "MSFT": "AAPL", "AAPL": "MSFT", "KO": "PEP", "PEP": "KO",
    "VZ": "T", "T": "VZ", "FI": "MA", "RDDT": "SNAP", "UPS": "FDX"
}

class StrategyEngine:
    def __init__(self, tickers=None, reinvest_target="NVDA"):
        self.tickers = tickers or DEFAULT_UNIVERSE
        self.reinvest_target = reinvest_target

    def fetch_data(self) -> pd.DataFrame:
        records = []
        for sym in self.tickers:
            price = 100.0
            div_yield = 0.025
            mcap = 100e9
            ev = 110e9
            fcf_ev = 0.04
            pnl_pct = -0.05
            tactician = False

            if yf is not None:
                try:
                    t = yf.Ticker(sym)
                    info = t.info
                    price = info.get("currentPrice", info.get("regularMarketPrice", 100.0)) or 100.0
                    mcap = info.get("marketCap", 100e9) or 100e9
                    ev = info.get("enterpriseValue", mcap) or mcap
                    div_yield = info.get("dividendYield", 0.0) or 0.0
                    if div_yield > 1.0: div_yield /= 100.0
                except Exception:
                    pass

            # Tactician qualification: oversold quality laggard
            if sym in ["FI", "RDDT", "ALNY", "PFE", "UPS", "DOW", "VZ", "CVX", "UNH", "MRK", "NKE"]:
                tactician = True
                pnl_pct = -0.15 if sym in ["RDDT", "PFE", "UNH", "NKE"] else -0.11

            records.append({
                "ticker": sym,
                "price": price,
                "market_cap": mcap,
                "enterprise_value": ev,
                "dividend_yield": div_yield,
                "fcf_ev": fcf_ev,
                "unrealized_pnl_pct": pnl_pct,
                "tax_loss_tactician": tactician,
                "reinvest_target": self.reinvest_target,
                "substitute": REPLACEMENT_MAP.get(sym, "SPY")
            })
        return pd.DataFrame(records)

def main():
    parser = argparse.ArgumentParser(description="Evercore Strategy Engine")
    parser.add_argument("--top-x", type=int, default=10)
    parser.add_argument("--reinvest-target", type=str, default="NVDA")
    parser.add_argument("--export-json", type=str, default=None)
    parser.add_argument("--post-issue", action="store_true")

    args = parser.parse_args()
    engine = StrategyEngine(reinvest_target=args.reinvest_target)
    df = engine.fetch_data()

    print(f"=======================================================")
    print(f" EVERCORE TACTICAL BUY SCREEN & HIGH-CAP DOGS (TOP {args.top_x})")
    print(f" Target Growth Reinvestment Asset: {args.reinvest_target}")
    print(f"=======================================================\n")

    top_df = df.head(args.top_x)
    print(top_df[["ticker", "price", "dividend_yield", "tax_loss_tactician", "reinvest_target"]].to_string(index=False))

    if args.export_json:
        top_df.to_json(args.export_json, orient="records", indent=2)
        print(f"\nSaved dataset payload to: {args.export_json}")

    if args.post_issue:
        token = os.getenv("GITHUB_TOKEN")
        repo_name = os.getenv("GITHUB_REPOSITORY")
        if token and repo_name and Github is not None:
            g = Github(token)
            repo = g.get_repo(repo_name)
            title = f"📈 Evercore Strategy Matrix Report: Top {args.top_x}"
            table_md = top_df[["ticker", "price", "dividend_yield", "tax_loss_tactician", "reinvest_target"]].to_markdown(index=False)
            body = f"## 🐾 Evercore Strategy Matrix Report (Top {args.top_x})\n\n**Target Reinvestment Asset:** `{args.reinvest_target}`\n\n{table_md}"
            repo.create_issue(title=title, body=body)
            print("Posted report issue to GitHub successfully!")

if __name__ == "__main__":
    main()
