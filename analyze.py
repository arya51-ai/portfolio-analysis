#!/usr/bin/env python3
"""
Portfolio Consolidation & Analysis

Merges CSV exports from multiple brokerage accounts into a unified view.
Detects duplicates by content hash, consolidates positions by ticker,
and provides per-account and consolidated performance metrics.

Usage:
  python3 analyze.py

Expects exports in ~/Downloads/portfolio*.csv with columns:
  Symbol, Quantity, Purchase Price, Current Price, Trade Date
"""
import csv, os, hashlib
from collections import defaultdict

FILES = [
    os.path.expanduser("~/Downloads/portfolio.csv"),
    os.path.expanduser("~/Downloads/portfolio (1).csv"),
    os.path.expanduser("~/Downloads/portfolio (2).csv"),
    os.path.expanduser("~/Downloads/portfolio (3).csv"),
    os.path.expanduser("~/Downloads/portfolio (4).csv"),
    os.path.expanduser("~/Downloads/portfolio (5).csv"),
    os.path.expanduser("~/Downloads/portfolio (6).csv"),
]
OUT = os.path.expanduser("~/portfolio-analysis")

def pf(s):
    """Parse float, return None on failure."""
    s = (s or "").strip()
    if s == "": return None
    try: return float(s)
    except: return None

# ---- duplicate file detection by content hash ----
print("="*70)
print("DUPLICATE DETECTION")
seen, unique, dupe_groups = {}, [], defaultdict(list)
for f in FILES:
    if not os.path.exists(f):
        continue
    with open(f, "rb") as fh:
        h = hashlib.md5(fh.read()).hexdigest()
    dupe_groups[h].append(os.path.basename(f))
    if h not in seen:
        seen[h] = f; unique.append(f)

for h, names in dupe_groups.items():
    if len(names) > 1:
        print("  IDENTICAL  ->", names)
print(f"  {len(FILES)} files checked, {len(unique)} unique kept")
print("="*70)

if not unique:
    print("\nNo portfolio files found. Place exports in ~/Downloads/portfolio*.csv")
    exit(0)

# ---- parse ----
holdings, watch = [], 0
for f in unique:
    acct = os.path.basename(f).replace(".csv","")
    with open(f, newline="") as fh:
        for row in csv.DictReader(fh):
            sym = (row["Symbol"] or "").strip()
            qty = pf(row["Quantity"]); pp = pf(row["Purchase Price"]); cp = pf(row["Current Price"])
            if not qty:
                watch += 1; continue
            holdings.append(dict(account=acct, symbol=sym, qty=qty,
                pp=pp, cp=cp,
                cost=(pp*qty if pp is not None else None),
                value=(cp*qty if cp is not None else 0.0),
                priced=cp is not None))

# ---- per account ----
print("\nPER-ACCOUNT (held positions only)")
print(f"{'account':<14}{'#pos':>5}{'cost':>14}{'value':>14}{'P/L':>14}{'P/L%':>8}")
acct_tot = defaultdict(lambda: [0,0.0,0.0])
for h in holdings:
    a = acct_tot[h["account"]]
    a[0]+=1; a[1]+= (h["cost"] or 0); a[2]+= h["value"]
for a in sorted(acct_tot):
    n,c,v = acct_tot[a]
    pl = v-c; pct = (pl/c*100) if c else 0
    print(f"{a:<14}{n:>5}{c:>14,.0f}{v:>14,.0f}{pl:>14,.0f}{pct:>7.0f}%")

# ---- consolidated ----
tcost = sum(h["cost"] or 0 for h in holdings)
tval  = sum(h["value"] for h in holdings)
print("\n" + "="*70)
print("CONSOLIDATED (all unique accounts)")
print(f"  Held positions : {len(holdings)}   (+ {watch} watchlist-only rows ignored)")
print(f"  Unique tickers : {len(set(h['symbol'] for h in holdings))}")
print(f"  Total cost basis : ${tcost:,.0f}")
print(f"  Current value    : ${tval:,.0f}")
print(f"  Unrealized P/L   : ${tval-tcost:,.0f}  ({(tval-tcost)/tcost*100:.1f}%)")
print("="*70)

# ---- concentration: top holdings by current value ----
print("\nTOP 15 HOLDINGS BY CURRENT VALUE")
print(f"{'sym':<8}{'value':>12}{'%port':>7}{'cost':>12}{'P/L':>12}{'P/L%':>8}")
for h in sorted(holdings, key=lambda x:-x["value"])[:15]:
    c=h["cost"] or 0; pl=h["value"]-c; pct=(pl/c*100) if c else 0
    print(f"{h['symbol']:<8}{h['value']:>12,.0f}{h['value']/tval*100:>6.1f}%{c:>12,.0f}{pl:>12,.0f}{pct:>7.0f}%")

# ---- winners / losers by $ ----
priced = [h for h in holdings if h["cost"]]
for h in priced: h["pl"]=h["value"]-h["cost"]
print("\nTOP 8 WINNERS ($)        |  TOP 8 LOSERS ($)")
w = sorted(priced, key=lambda x:-x["pl"])[:8]
l = sorted(priced, key=lambda x:x["pl"])[:8]
for a,b in zip(w,l):
    print(f"  {a['symbol']:<6}{a['pl']:>+11,.0f}     |    {b['symbol']:<6}{b['pl']:>+11,.0f}")

# ---- damage stats ----
underwater = [h for h in priced if h["value"] < h["cost"]]
down90 = [h for h in priced if h["value"] < 0.10*h["cost"]]
dead = [h for h in holdings if (not h["priced"]) or (h["cp"] is not None and h["cp"] < 0.05)]
warrants = [h for h in holdings if h["symbol"].endswith("W") or "-WT" in h["symbol"] or h["symbol"].endswith("WS")]
cost_in_down90 = sum(h["cost"] for h in down90)
print("\nDAMAGE STATS")
print(f"  Positions underwater     : {len(underwater)}/{len(priced)}")
print(f"  Down >90% from cost      : {len(down90)}  (${cost_in_down90:,.0f} cost basis, now ${sum(h['value'] for h in down90):,.0f})")
print(f"  Dead/delisted (~$0 or no price): {len(dead)}")
print(f"  Warrant positions        : {len(warrants)}")

# ---- write merged-by-symbol artifact ----
os.makedirs(OUT, exist_ok=True)
bysym = defaultdict(lambda: dict(qty=0.0, cost=0.0, value=0.0, cp=None, accts=set()))
for h in holdings:
    d = bysym[h["symbol"]]
    d["qty"]+=h["qty"]; d["cost"]+=(h["cost"] or 0); d["value"]+=h["value"]
    d["cp"]=h["cp"]; d["accts"].add(h["account"])
with open(os.path.join(OUT,"by_symbol.csv"),"w",newline="") as fh:
    wri=csv.writer(fh); wri.writerow(["symbol","total_qty","avg_cost","total_cost","cur_price","cur_value","pl","pl_pct","num_accounts"])
    for s,d in sorted(bysym.items(), key=lambda kv:-kv[1]["value"]):
        avg=d["cost"]/d["qty"] if d["qty"] else 0; pl=d["value"]-d["cost"]; pct=(pl/d["cost"]*100) if d["cost"] else 0
        wri.writerow([s,round(d["qty"],2),round(avg,4),round(d["cost"],2),d["cp"],round(d["value"],2),round(pl,2),round(pct,1),len(d["accts"])])
print(f"\nWrote {OUT}/by_symbol.csv ({len(bysym)} unique tickers)")
