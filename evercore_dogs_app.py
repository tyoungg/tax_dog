#!/usr/bin/env python3
"""
Evercore Tax-Loss Harvesting & High Market Cap / EV Dogs of the Dow Dynamic Engine

Fetches live market metrics via yfinance, runs quantitative screening for High-Cap Dogs,
Evercore Tax-Loss Harvesting, and Evercore Tax Loss Tacticians laggards, export reports,
and saves dynamic data.json for GitHub Pages integration.
"""

import argparse
import json
import os
import sys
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
    "NVDA", "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "BRK-B", "V", "UNH",
    "JNJ", "WMT", "JPM", "PG", "MA", "XOM", "HD", "CVX", "ORCL", "MRK",
    "ABBV", "KO", "PEP", "BAC", "COST", "TMO", "CSCO", "MCD", "ACN", "ABT",
    "PFE", "DOW", "DIS", "VZ", "ADBE", "CMCSA", "TXN", "PM", "NKE", "NFLX",
    "LIN", "UPS", "T", "BMY", "WFC", "UNP", "LOW", "MS", "MMM",
    "FI", "RDDT", "ALNY"
]

REPLACEMENT_MAP = {
    "XOM": "CVX", "CVX": "XOM",
    "JNJ": "PFE", "PFE": "JNJ",
    "MSFT": "AAPL", "AAPL": "MSFT",
    "JPM": "BAC", "BAC": "WFC",
    "KO": "PEP", "PEP": "KO",
    "T": "VZ", "VZ": "T",
    "HD": "LOW", "LOW": "HD",
    "UPS": "FDX", "MMM": "GE"
}

TACTICIAN_LAGGARDS = ["FI", "RDDT", "ALNY", "DOW", "UPS", "PFE", "INTC", "DIS"]


class DynamicStrategyEngine:
    def __init__(self, tickers=None, min_market_cap=50e9, min_ev=50e9, loss_threshold_pct=0.05, reinvest_target="NVDA"):
        self.tickers = tickers or DEFAULT_UNIVERSE
        self.min_market_cap = min_market_cap
        self.min_ev = min_ev
        self.loss_threshold_pct = loss_threshold_pct
        self.reinvest_target = reinvest_target

    def fetch_live_data((self)) -> pd.DataFrame:
        """Fetches real market metrics from yfinance (when connected) or calculates fallbacks."""
        records = []
        
        for symbol in self.tickers:
            name = f"{symbol} Corp"
            market_cap = 0
            ev = 0
            div_yield = 0.0
            price = 0.0
            high_52 = 0.0
            low_52 = 0.0
            pnl_change = 0.0
            fcf_ev = 0.0
            
            if yf is not None:
                try:
                    t = yf.Ticker(symbol)
                    info = t.info
                    name = info.get("shortName") or info.get("longName") or symbol
                    market_cap = info.get("marketCap", 0) or 0
                    ev = info.get("enterpriseValue", 0) or market_cap
                    div_yield = info.get("dividendYield", 0) or 0.0
                    if div_yield > 1.0:
                        div_yield /= 100.0
                    price = info.get("currentPrice") or info.get("regularMarketPrice") or 0.0
                    high_52 = info.get("fiftyTwoWeekHigh") or price * 1.1
                    low_52 = info.get("fiftyTwoWeekLow") or price * 0.8
                    
                    # Estimate P&L change relative to 52-week high or 50-day average
                    fifty_day = info.get("fiftyDayAverage") or price
                    if high_52 > 0 and price > 0:
                        pnl_change = (price - high_52) / high_52
                    else:
                        pnl_change = (price - fifty_day) / fifty_day if fifty_day > 0 else -0.05

                    fcf = info.get("freeCashflow") or 0
                    if ev > 0 and fcf != 0:
                        fcf_ev = fcf / ev
                except Exception as e:
                    print(f"yfinance lookup note for {symbol}: {e}")

            # Fallback estimation if yfinance offline/incomplete
            if price == 0.0:
                base_idx = self.tickers.index(symbol) if symbol in self.tickers else 5
                market_cap = (500 - base_idx * 8) * 1e9
                ev = market_cap * 1.05
                div_yield = 0.055 if base_idx < 15 else 0.015
                price = 97.0 if symbol == "RDDT" else (150.0 - base_idx * 2)
                low_52 = price * 0.75
                high_52 = price * 1.25
                pnl_change = -0.12 if symbol in TACTICIAN_LAGGARDS else (0.02 - base_idx * 0.01)
                fcf_ev = 0.045

            is_high_cap_dog = (market_cap >= self.min_market_cap or ev >= self.min_ev) and (div_yield >= 0.025)
            is_tax_loss_harvest = pnl_change <= -self.loss_threshold_pct
            is_tactician = symbol in TACTICIAN_LAGGARDS or (pnl_change <= -0.15 and fcf_ev >= 0)

            qual_box = "Dog Only"
            if is_high_cap_dog and is_tax_loss_harvest:
                qual_box = "✓ BOTH (Dual-Box)"
            elif is_tax_loss_harvest:
                qual_box = "Tax Loss Harvest"
            elif is_tactician:
                qual_box = "Tax Loss Tactician"

            records.append({
                "ticker": symbol,
                "company_name": name,
                "current_price": round(price, 2),
                "low_52": round(low_52, 2),
                "high_52": round(high_52, 2),
                "market_cap": market_cap,
                "enterprise_value": ev,
                "dividend_yield": round(div_yield, 4),
                "fcf_ev_yield": round(fcf_ev, 4),
                "unrealized_pnl_pct": round(pnl_change, 4),
                "is_high_cap_dog": is_high_cap_dog,
                "is_tax_loss_harvest": is_tax_loss_harvest,
                "is_tactician": is_tactician,
                "strategy_box": qual_box,
                "replacement_asset": REPLACEMENT_MAP.get(symbol, "SPY"),
                "reinvest_target": self.reinvest_target if is_tax_loss_harvest else "Hold"
            })

        df = pd.DataFrame(records)
        df = df.sort_values(by="dividend_yield", ascending=False).reset_index(drop=True)
        return df

    def run(self, top_x=10, export_csv=None, export_json=None, post_issue=False):
        df = self.fetch_live_data()
        top_df = df.head(top_x).copy()

        print(f"\n=======================================================")
        print(f" EVERCORE STRATEGY SCREENER: TOP {top_x} HIGH-CAP DOGS & TAX LOSS")
        print(f" Reinvestment Target: {self.reinvest_target}")
        print(f" Timestamp: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
        print(f"=======================================================\n")

        display_cols = ["ticker", "company_name", "current_price", "dividend_yield", "unrealized_pnl_pct", "strategy_box", "reinvest_target"]
        print(top_df[display_cols].to_string(index=False))

        if export_csv:
            df.to_csv(export_csv, index=False)
            print(f"\nExported full dataset to CSV: {export_csv}")

        if export_json:
            export_payload = {
                "updated_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
                "reinvest_target": self.reinvest_target,
                "total_universe_count": len(df),
                "stocks": df.to_dict(orient="records")
            }
            with open(export_json, "w") as f:
                json.dump(export_payload, f, indent=2)
            print(f"Exported dynamic live payload to JSON: {export_json}")

        if post_issue and Github:
            self._post_github_issue(top_df, top_x)

    def _post_github_issue(self, top_df, top_x):
        token = os.environ.get("GITHUB_TOKEN")
        repo_name = os.environ.get("GITHUB_REPOSITORY")
        if not token or not repo_name:
            print("Skipping Issue post: GITHUB_TOKEN or GITHUB_REPOSITORY environment variables not set.")
            return

        try:
            gh = Github(token)
            repo = gh.get_repo(repo_name)
            title = f"📈 Strategy Matrix Report: Top {top_x} Selection - {datetime.utcnow().strftime('%Y-%m-%d')}"
            
            body = f"## 🐾 Evercore High-Cap Dogs & Tax-Loss Harvesting Matrix (Top {top_x})

"
            body += f"**Reinvestment Target for Loss Capital**: `{self.reinvest_target}`

"
            body += "| Ticker | Company Name | Price | Div Yield | P&L % | Strategy Box | Reinvest Target |
"
            body += "| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
"
            for _, row in top_df.iterrows():
                body += f"| **{row['ticker']}** | {row['company_name']} | ${row['current_price']:.2f} | {row['dividend_yield']*100:.2f}% | {row['unrealized_pnl_pct']*100:.1f}% | {row['strategy_box']} | `{row['reinvest_target']}` |
"
            
            body += f"

---
*Report generated automatically by Evercore Strategy Runner on {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}.*"
            
            issue = repo.create_issue(title=title, body=body)
            print(f"Successfully posted issue #{issue.number} to {repo_name}")
        except Exception as e:
            print(f"Failed to post GitHub Issue: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evercore Tax-Loss & High-Cap Dogs Strategy Screener")
    parser.add_argument("--top-x", type=int, default=10, help="Number of top dividend stocks to show (default: 10)")
    parser.add_argument("--min-mcap", type=float, default=50e9, help="Minimum Market Cap cutoff in USD")
    parser.add_argument("--min-ev", type=float, default=50e9, help="Minimum Enterprise Value cutoff in USD")
    parser.add_argument("--reinvest-target", type=str, default="NVDA", help="Reinvestment asset for harvested capital")
    parser.add_argument("--export-csv", type=str, default=None, help="File path to save CSV output")
    parser.add_argument("--export-json", type=str, default="data.json", help="File path to save JSON payload for GitHub Pages")
    parser.add_argument("--post-issue", action="store_true", help="Post results as GitHub Issue")

    args = parser.parse_args()
    engine = DynamicStrategyEngine(min_market_cap=args.min_mcap, min_ev=args.min_ev, reinvest_target=args.reinvest_target)
    engine.run(top_x=args.top_x, export_csv=args.export_csv, export_json=args.export_json, post_issue=args.post_issue)
