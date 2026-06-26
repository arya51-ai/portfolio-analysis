# Portfolio Analysis Toolkit

A Python toolkit for analyzing multi-account stock portfolios: consolidation, tax-loss harvesting opportunities, concentration analysis, and performance tracking.

## Features

- **Duplicate detection** — identifies identical exports from multiple brokers
- **Multi-account consolidation** — merges positions across all accounts with cross-reference tracking
- **Tax-loss harvesting analysis** — categorizes losses by holding period for strategic tax planning
- **Concentration analysis** — identifies top holdings and risk concentration
- **Damage assessment** — flags underwater positions, dead weight (down >90%), and warrant holdings
- **Winner/loser tracking** — sorts by realized and unrealized P/L
- **Symbol aggregation** — rolls up positions by ticker across all accounts

## Quick Start

### Setup

```bash
git clone https://github.com/yourusername/portfolio-analysis.git
cd portfolio-analysis
python3 -m pip install --upgrade pip  # optional
```

### Export Your Data

Export holdings from each of your brokerage accounts as CSV:

**Required columns:** `Symbol`, `Quantity`, `Purchase Price`, `Current Price`, `Trade Date`

Example format (compatible with most brokers):
```
Symbol,Quantity,Purchase Price,Current Price,Trade Date
AAPL,10,150.00,180.00,20240101
MSFT,5,300.00,420.00,20230615
```

Place all exports in your Downloads folder:
```
~/Downloads/portfolio.csv
~/Downloads/portfolio (1).csv
~/Downloads/portfolio (2).csv
```

### Run Analysis

```bash
python3 analyze.py
```

Output:
- Console summary (per-account breakdown, consolidated stats, top holdings, winners/losers, damage assessment)
- `by_symbol.csv` — aggregated by ticker across all accounts

### Tax-Loss Harvesting

For tax planning within a fiscal year:

```bash
python3 tax.py
```

Shows:
- Total unrealized gains and losses
- Harvestable losses segmented by holding period (>1 year, <1 year, unknown date)
- Dead weight holdings (down >90%)
- Taxable gains available to offset harvested losses

## How It Works

### Consolidation (analyze.py)

1. **Duplicate detection:** MD5 hash of each file to identify and drop duplicates
2. **Parsing:** Extracts qty, purchase price (cost basis), current price from each export
3. **Per-account summary:** Shows account-level totals and P/L%
4. **Consolidated view:** Merges all accounts, calculates net position, concentration
5. **Damage stats:** Flags positions underwater, severely underwater (>90% loss), delisted, warrants
6. **Symbol aggregation:** Rolls up duplicates by ticker, tracks which accounts hold each position

### Tax Planning (tax.py)

1. **Trade date parsing:** Extracts holding period from trade dates
2. **Loss categorization:** Separates harvested losses into long-term (>1yr) and short-term
3. **Dead weight:** Identifies candidates down >90% for immediate tax planning
4. **Offsetting gains:** Calculates net gains and loss-offset capacity

## File Structure

```
.
├── README.md              # This file
├── analyze.py             # Multi-account consolidation & performance analysis
├── tax.py                 # Tax-loss harvesting categorization
├── quant.py               # Quantitative metrics & statistics
├── decide_call_sheet.py   # Decision framework for tax/reallocation actions
├── sample_portfolio.csv   # Example export format
└── .gitignore
```

## Example Output

```
CONSOLIDATED (all unique accounts)
  Held positions : 45   (+ 2 watchlist-only rows ignored)
  Unique tickers : 40
  Total cost basis : $150,000
  Current value    : $145,320
  Unrealized P/L   : $-4,680  (-3.1%)

TOP 15 HOLDINGS BY CURRENT VALUE
sym     value    %port  cost       P/L      P/L%
AAPL  45,000.0   31.0% 42,000.0  3,000.0    7.1%
MSFT  38,500.0   26.5% 36,200.0  2,300.0    6.4%
TSLA  22,100.0   15.2% 28,000.0 -5,900.0  -21.1%
...
```

## Tax Implications

This toolkit helps identify opportunities but is not tax advice. Consult a tax professional before executing any harvest. Key considerations:

- **Holding periods:** Positions held >1 year qualify for long-term capital gains rates
- **Wash sales:** Repurchasing a substantially identical security within 30 days cancels the loss
- **Net deduction cap:** Individuals can deduct net capital losses up to $3,000/year against ordinary income
- **Carryforward:** Excess losses carry to future years indefinitely

## Contributing

Bug reports and pull requests welcome. If you find data export format issues, file an issue with:
- Broker name
- Column headers from your export
- Sample row (with data redacted)

## License

MIT
