# Evercore Tax-Loss Harvesting & High-Cap Dogs of the Dow README

An automated, tax-aware quantitative investment engine that combines Evercore-style Direct Indexing tax-loss harvesting with an expanded High Market Capitalization / Enterprise Value (EV) Dogs of the Dow strategy.

## Strategy Overview

### 1. High Market Cap & Enterprise Value "Dogs of the Dow"
The traditional Dogs of the Dow strategy selects the 10 highest dividend-yielding stocks within the 30 components of the Dow Jones Industrial Average (DJIA) and rebalances them annually.

This application modernizes and expands the universe beyond the DJIA:
- Expanded Universe: Filters large-cap blue-chip equities with Market Capitalization > $50B or Enterprise Value (EV) > $50B.
- Capital Structure Accounting: Evaluating by Enterprise Value captures heavily capitalized, asset-rich companies (including high-debt/high-yield blue chips) rather than equity market capitalization alone.
- Dividend Yield Ranking: Ranks the top N stocks (Top 10, Top 20, or Top 50) by dividend yield to target temporarily undervalued, cash-generative industry leaders.

### 2. Evercore Direct Indexing & Tax-Loss Harvesting
Rather than holding broad pooled index ETFs, holding individual constituent stocks allows for lot-level tax accounting:
- Year-Round Loss Harvesting: Continuously identifies tax lots with unrealized losses exceeding minimum thresholds (e.g., >= 5.0% unrealized loss or >= $250 dollar loss).
- 30-Day IRS Wash-Sale Compliance: Verifies that no purchase of the same or "substantially identical" security occurred within 30 days before or after the harvest date.
- Correlated Replacement Assets: Automatically pairs harvested stocks with sector-correlated benchmark proxies (e.g., swapping XOM for CVX, JNJ for PFE, MSFT for AAPL) to preserve overall market beta and exposure during the 30-day wash-sale restriction window.

## Code Structure

- config.py: Strategy parameters, cutoffs and replacement mappings
- screener.py: High Market Cap / EV "Dogs" quantitative screener
- tax_lot_engine.py: Evercore tax-lot tracking & wash-sale manager
- github_bot.py: Automated Issue reporting bot
- main.py: Strategy orchestrator script
- requirements.txt: Python package dependencies

## Configuration Parameters

- MIN_MARKET_CAP_USD: $50,000,000,000
- MIN_ENTERPRISE_VALUE_USD: $50,000,000,000
- TOP_N_DOGS: 10 (configurable to 20 or 50)
- MIN_HARVEST_LOSS_PCT: 0.05 (5.0%)
- MIN_HARVEST_LOSS_USD: $250.00
- WASH_SALE_DAYS: 30 days

## Execution & Scheduling

- Scheduled Execution: Runs automatically via scheduled workflows.
- On-Demand Execution: Can be manually triggered at any time or run locally on demand.
- Annual & Ongoing Rebalancing:
  - Dogs Strategy: Rebalanced annually or quarterly based on yield shifts.
  - Tax-Loss Harvesting: Continuous, year-round scans to capture volatility dips.

## Disclaimer
This repository is built for quantitative strategy simulation and research purposes. Tax-loss harvesting rules and wash-sale compliance should be verified with a certified tax professional.
