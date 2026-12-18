# Portfolio Analysis Toolkit

Portfolio Analysis Toolkit is a set of Python scripts that consolidate multi-account stock CSV exports and report tax-loss harvest candidates, concentration, and performance.

## What you need

- Python 3
- One CSV export per brokerage account

Required columns: `Symbol`, `Quantity`, `Purchase Price`, `Current Price`, `Trade Date`

```
Symbol,Quantity,Purchase Price,Current Price,Trade Date
AAPL,10,150.00,180.00,20240101
MSFT,5,300.00,420.00,20230615
```

Place the exports in Downloads:

```
~/Downloads/portfolio.csv
~/Downloads/portfolio (1).csv
~/Downloads/portfolio (2).csv
```

`sample_portfolio.csv` in this repo matches that column layout.

## Run

1. Clone the repo.

```bash
git clone https://github.com/arya51-ai/portfolio-analysis.git
cd portfolio-analysis
python3 -m pip install --upgrade pip  # optional
```

2. Consolidate the accounts.

```bash
python3 analyze.py
```

The console prints a per-account breakdown, consolidated stats, top holdings, winners and losers, and a damage assessment. The script also writes `by_symbol.csv`, rolled up by ticker across accounts.

3. Print the tax-loss report for a fiscal year.

```bash
python3 tax.py
```

`tax.py` prints total unrealized gains and losses, harvestable losses by holding period (more than 1 year, less than 1 year, unknown date), dead weight holdings (down more than 90%), and taxable gains available to offset harvested losses.

## What the scripts cover

- Duplicate detection: identical broker exports are dropped by MD5 hash of the file
- Multi-account consolidation: positions merge, with a record of which accounts hold each ticker
- Tax-loss harvesting: losses split by holding period
- Concentration: top holdings and how much of the book they are
- Damage flags: underwater positions, dead weight (down more than 90%), delisted names, and warrant holdings
- Winner and loser lists, sorted by realized and unrealized P/L
- Symbol aggregation into `by_symbol.csv`

`quant.py` is quantitative metrics and statistics. `decide_call_sheet.py` is a decision framework for tax and reallocation actions. The run steps above cover `analyze.py` and `tax.py`.

## How analyze.py works

1. Hash each file with MD5 and drop duplicates.
2. Read quantity, purchase price (cost basis), and current price from each export.
3. Print account-level totals and P/L%.
4. Merge the accounts into one book and compute concentration.
5. Flag positions that are underwater, down more than 90%, delisted, or warrants.
6. Roll positions up by ticker and record which accounts hold each one.

## How tax.py works

1. Read the holding period from the trade date.
2. Split harvestable losses into long-term (more than 1 year) and short-term.
3. List dead weight candidates (down more than 90%).
4. Compute net gains and how much loss can offset them.

## Files

```
.
├── README.md              # This file
├── analyze.py             # Multi-account consolidation and performance
├── tax.py                 # Tax-loss harvesting categorization
├── quant.py               # Quantitative metrics and statistics
├── decide_call_sheet.py   # Decision framework for tax and reallocation actions
├── sample_portfolio.csv   # Example export format
└── .gitignore
```

## Example output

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

## Tax notes

These scripts list candidates. They are not tax advice. Consult a tax professional before executing any harvest.

- Positions held more than 1 year fall under long-term capital gains rates.
- Wash sale: repurchasing a substantially identical security within 30 days cancels the loss.
- Individuals can deduct net capital losses up to $3,000 a year against ordinary income.
- Excess losses carry forward to later years.

## Contributing

Bug reports and pull requests are welcome. For a data export the parser does not recognize, open an issue with:

- Broker name
- Column headers from the export
- One sample row, with data redacted

## License

MIT
