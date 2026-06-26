#!/usr/bin/env python3
"""
Tax-Loss Harvesting Analysis

Categorizes unrealized losses by holding period for strategic tax planning.
Identifies candidates for tax-loss harvesting and calculates offsetting capacity.

Usage:
  python3 tax.py

Expects: ~/Downloads/portfolio*.csv exports with Trade Date column
"""
import csv, os
from datetime import date

FILES = [
    os.path.expanduser("~/Downloads/portfolio.csv"),
    os.path.expanduser("~/Downloads/portfolio (1).csv"),
    os.path.expanduser("~/Downloads/portfolio (2).csv"),
    os.path.expanduser("~/Downloads/portfolio (3).csv"),
    os.path.expanduser("~/Downloads/portfolio (4).csv"),
    os.path.expanduser("~/Downloads/portfolio (5).csv"),
    os.path.expanduser("~/Downloads/portfolio (6).csv"),
]
TODAY = date.today()

def pf(s):
    s=(s or "").strip()
    try: return float(s) if s else None
    except: return None

def is_long_term(td):
    """Returns True if >1 year old, False if <1 year, None if unknown date."""
    td=(td or "").strip()
    if len(td)!=8: return None
    try:
        d=date(int(td[:4]),int(td[4:6]),int(td[6:]))
        return (TODAY-d).days>365
    except: return None

H=[]
for f in FILES:
    if not os.path.exists(f):
        continue
    for r in csv.DictReader(open(f,newline="")):
        q=pf(r["Quantity"]); pp=pf(r["Purchase Price"]); cp=pf(r["Current Price"])
        if not q: continue
        cost=pp*q if pp is not None else None
        val=cp*q if cp is not None else 0.0
        if cost is None: continue
        H.append(dict(sym=r["Symbol"].strip(),cost=cost,val=val,pl=val-cost,longterm=is_long_term(r["Trade Date"])))

if not H:
    print("No portfolio data found. Export from your brokerages to ~/Downloads/portfolio*.csv")
    exit(0)

win=[h for h in H if h["pl"]>0]; los=[h for h in H if h["pl"]<0]
gg=sum(h["pl"] for h in win); gl=-sum(h["pl"] for h in los)
print(f"Positions with cost basis : {len(H)}")
print(f"  Winners {len(win):>3}   gross unrealized GAIN : ${gg:>12,.0f}")
print(f"  Losers  {len(los):>3}   gross unrealized LOSS : ${gl:>12,.0f}")
print(f"  Net                              : ${gg-gl:>12,.0f}")
print()
ltl=sum(-h["pl"] for h in los if h["longterm"] is True)
stl=sum(-h["pl"] for h in los if h["longterm"] is False)
unk=sum(-h["pl"] for h in los if h["longterm"] is None)
print("Harvestable LOSS by holding period (trade dates approximate):")
print(f"  Long-term (>1yr) : ${ltl:>12,.0f}")
print(f"  Short-term       : ${stl:>12,.0f}")
print(f"  Unknown date     : ${unk:>12,.0f}")
print()
ltg=sum(h["pl"] for h in win if h["longterm"] is True)
print(f"Gross gains sitting in WINNERS (sellable, gains absorbed by harvested losses): ${gg:,.0f}")
print(f"  of which long-term: ${ltg:,.0f}")
print()
# the 'just clear it' bucket: down >90%
dead=[h for h in H if h["val"]<0.10*h["cost"]]
print(f"'Dead weight' (down >90%): {len(dead)} names, cost ${sum(h['cost'] for h in dead):,.0f} -> now ${sum(h['val'] for h in dead):,.0f}")
print(f"  Harvestable loss locked in this bucket alone: ${sum(h['cost']-h['val'] for h in dead):,.0f}")
