# Evercore Tax-Loss Harvesting & High-Cap Dogs of the Dow Application

An automated, tax-aware quantitative investment engine that combines **Evercore-style Direct Indexing tax-loss harvesting** across a public market universe with an expanded **High Market Capitalization / Enterprise Value (EV) Dogs of the Dow strategy**.

---

## 📌 Strategy Overview

### 1. High Market Cap & Enterprise Value "Dogs of the Dow"
The traditional *Dogs of the Dow* strategy selects the 10 highest dividend-yielding stocks within the 30 components of the Dow Jones Industrial Average (DJIA) and rebalances them annually.

This application modernizes and expands the universe beyond the DJIA:
* **Expanded Universe**: Filters large-cap blue-chip equities with **Market Capitalization > $50B** or **Enterprise Value (EV) > $50B** ($EV = \text{Market Cap} + \text{Total Debt} - \text{Cash}$).
* **Capital Structure Accounting**: Evaluating by Enterprise Value captures heavily capitalized, asset-rich companies rather than equity market capitalization alone.
* **Dividend Yield Ranking**: Dynamically ranks the top $N$ stocks (Top 10, Top 20, or Top 50) by dividend yield to target temporarily undervalued, cash-generative industry leaders.

### 2. Evercore Direct Indexing & Tax-Loss Harvesting (Market-Wide)
Rather than holding a single pooled index ETF or scanning personal holdings, Evercore's Direct Indexing holds individual constituent equities across a market index:
* **Market-Wide Loss Reserves**: Scans the index/universe for constituents experiencing price drawdowns (e.g., $\ge 5.0\%$ drawdown from highs) to build harvestable loss reserves.
* **Reinvestment in High-Conviction Growth (e.g., Nvidia)**: Capital harvested from underperforming index positions is freed up to immediately purchase target growth anchors like **Nvidia (NVDA)** or target index weightings without incurring a net tax penalty on realized gains.
* **Wash-Sale Compliance**: Ensures 30-day clearance windows before repurchasing identical securities.

---

## 🏗️ Repository Code Structure

* **`evercore_dogs_app.py`**: Standalone dynamic Python application for market screening, dividend ranking, drawdown tax-loss reserve identification, and growth reinvestment targeting.
* **`requirements.txt`**: Python library dependencies for running the app.
* **`README.md`**: Complete repository documentation and strategy specifications.
* **`config.py`**: Configuration constants (EV threshold, loss percent, target tickers).
* **`.github/workflows/strategy_cron.yml`**: Scheduled GitHub Actions runner.

---

## ⚙️ Installation & Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Dynamic Python App
```bash
# Run default Top 10 High-Cap Dogs + Tax Loss Reserve Screener (reinvesting in NVDA)
python evercore_dogs_app.py --top-x 10 --reinvest-target NVDA

# Run Top 20 Cutoff with a custom Enterprise Value filter ($100B)
python evercore_dogs_app.py --top-x 20 --min-ev 100000000000 --reinvest-target NVDA

# Export findings to CSV or chart
python evercore_dogs_app.py --top-x 50 --export-csv top50_matrix.csv --plot-chart top50_chart.png
```

---

## ⚙️ Configuration Parameters (`config.py`)

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `MIN_MARKET_CAP_USD` | `$50,000,000,000` | Minimum Market Capitalization filter |
| `MIN_ENTERPRISE_VALUE_USD` | `$50,000,000,000` | Minimum Enterprise Value filter |
| `TOP_N_DOGS` | `10` | Top dividend yielders to select (configurable to 20 or 50) |
| `MIN_HARVEST_LOSS_PCT` | `0.05` (5.0%) | Minimum market drawdown to qualify for tax loss harvest reserve |
| `DEFAULT_REINVEST_TARGET` | `"NVDA"` | Target growth asset for harvested capital reallocation |
| `WASH_SALE_DAYS` | `30` | IRS Wash-Sale restriction window (days) |

---

## ⏱️ Execution & Timing

* **Scheduled Automation**: Runs automatically via GitHub Actions workflows.
* **On-Demand Runs**: Can be executed dynamically at any time (now, next month, or next year).
* **Rebalancing Cadence**:
  * **Dogs Strategy**: Rebalanced annually or quarterly based on yield shifts.
  * **Tax-Loss Harvesting**: Continuous, year-round scans across market drawdowns.

---

## ⚠️ Disclaimer
*This application is built for quantitative strategy simulation and research purposes. Tax-loss harvesting rules and wash-sale compliance should be verified with a certified tax professional.*
