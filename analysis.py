"""Euro-area yield curve, 2s10s slope, sovereign spreads vs Bund, and a DV01-neutral curve trade.

Run:  uv run python analysis.py            (uses the cached data in data/ if present)
      uv run python analysis.py --refresh  (downloads fresh data from the ECB)
      uv run python analysis.py --lang fr  (French figures in figures/fr/)
Outputs: figures/*.png and results/summary.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from curve_rv import bonds
from curve_rv.data import MATURITIES, aaa_curve, source_urls, ten_year

ROOT = Path(__file__).parent
for d in ("figures", "results", "data"):
    (ROOT / d).mkdir(exist_ok=True)
REFRESH = "--refresh" in sys.argv
LANG = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "en"
FIG = ROOT / ("figures/fr" if LANG == "fr" else "figures")
FIG.mkdir(parents=True, exist_ok=True)
L = {
    "en": {"date": "%d %b %Y", "lags": ("1 year earlier", "2 years earlier"), "c": "Euro-area AAA government spot curve",
           "inv": "inverted (10y < 2y)", "sl": "2s10s slope, AAA curve (bp) — now {:+.0f} bp",
           "src1": "Source: ECB Data Portal, YC dataset (Svensson spot rates, AAA-rated euro-area central government bonds).",
           "sp": "{} 10y − Bund 10y", "st": "10-year sovereign spreads over Germany (bp, monthly)",
           "src2": "Source: ECB Data Portal, IRS dataset (long-term interest rates for convergence purposes).",
           "fi": "France 10y minus Italy 10y (bp): above zero, France pays more than Italy"},
    "fr": {"date": "%d/%m/%Y", "lags": ("1 an plus tôt", "2 ans plus tôt"), "c": "Courbe des taux zéro-coupon des États AAA de la zone euro",
           "inv": "inversée (10 ans < 2 ans)", "sl": "Pente 2 ans-10 ans, courbe AAA (pb) : {:+.0f} pb aujourd'hui",
           "src1": "Source : BCE, jeu de données YC (taux zéro-coupon, modèle de Svensson, emprunts d'État notés AAA de la zone euro).",
           "sp": "{} 10 ans − Bund 10 ans", "st": "Écart de taux à 10 ans avec l'Allemagne (pb, mensuel)",
           "src2": "Source : BCE, jeu de données IRS (taux d'intérêt à long terme, critère de convergence).",
           "fi": "Taux à 10 ans France moins Italie (pb) : au-dessus de zéro, la France paie plus cher que l'Italie"},
}[LANG]
NAMES = {"en": {"FR": "FR", "IT": "IT", "ES": "ES"}, "fr": {"FR": "France", "IT": "Italie", "ES": "Espagne"}}[LANG]

# --- Data (cached for reproducibility) -------------------------------------
curve_file, tenyr_file = ROOT / "data/aaa_curve.csv", ROOT / "data/ten_year.csv"
if REFRESH or not curve_file.exists():
    aaa_curve().to_csv(curve_file)
if REFRESH or not tenyr_file.exists():
    pd.concat([ten_year(c) for c in ("DE", "FR", "IT", "ES")], axis=1).to_csv(tenyr_file)
curve = pd.read_csv(curve_file, index_col=0, parse_dates=True)
ty = pd.read_csv(tenyr_file, index_col=0, parse_dates=True).loc["1999":]

# --- 1. Curve shape --------------------------------------------------------
years = {"3M": 0.25, "6M": 0.5, "1Y": 1, "2Y": 2, "3Y": 3, "5Y": 5, "7Y": 7, "10Y": 10, "15Y": 15, "20Y": 20, "30Y": 30}
x = [years[m] for m in MATURITIES]
last = curve.index[-1]
snapshots = {f"{last:{L['date']}}": last}
for lag, lab in zip((1, 2), L["lags"]):
    d = curve.index[curve.index.get_indexer([last - pd.DateOffset(years=lag)], method="nearest")[0]]
    snapshots[f"{d:{L['date']}} ({lab})"] = d

slope = (curve["10Y"] - curve["2Y"]) * 100  # bp
slope_now = slope.iloc[-1]
slope_pct = (slope < slope_now).mean()
inverted_share = (slope < 0).mean()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.5), gridspec_kw={"width_ratios": [1, 1.6]})
for lab, d in snapshots.items():
    ax1.plot(x, curve.loc[d, MATURITIES].to_numpy(), marker="o", ms=3, label=lab)
ax1.set_xscale("log")
ax1.set_xticks(x, MATURITIES, fontsize=7)
ax1.set_title(L["c"], fontsize=10)
ax1.set_ylabel("%")
ax1.legend(fontsize=7)
ax2.plot(slope.index, slope, color="black", lw=0.8)
ax2.fill_between(slope.index, slope, 0, where=slope < 0, color="tab:red", alpha=0.35, label=L["inv"])
ax2.axhline(0, color="grey", lw=0.6)
ax2.set_title(L["sl"].format(slope_now))
ax2.legend(fontsize=7)
fig.text(0.01, 0.01, L["src1"], fontsize=7, color="grey")
fig.tight_layout()
fig.savefig(FIG / "curve_and_slope.png", dpi=150)

# --- 2. Sovereign spreads vs Bund -------------------------------------------
spreads = pd.DataFrame({f"{c}-DE": (ty[c] - ty["DE"]) * 100 for c in ("FR", "IT", "ES")})
spreads["FR-IT"] = (ty["FR"] - ty["IT"]) * 100
window = 60  # months (5 years)
z = (spreads - spreads.rolling(window).mean()) / spreads.rolling(window).std()
sl = spreads.iloc[-1]
zl = z.iloc[-1]
fr_above_it = spreads.index[spreads["FR-IT"] > 0]
first_cross = None
if len(fr_above_it) and spreads["FR-IT"].iloc[-1] > 0:
    run = spreads["FR-IT"] > 0
    start = run[::-1].idxmin()  # last month where FR <= IT
    first_cross = spreads.index[spreads.index.get_loc(start) + 1]

fig, ax = plt.subplots(figsize=(11, 4.5))
for col, colr in (("FR-DE", "tab:blue"), ("IT-DE", "tab:green"), ("ES-DE", "tab:orange")):
    ax.plot(spreads.index, spreads[col], color=colr, lw=1.2, label=L["sp"].format(NAMES[col[:2]]))
ax.axhline(0, color="grey", lw=0.6)
ax.set_title(L["st"])
ax.set_ylabel("pb" if LANG == "fr" else "bp")
ax.legend(fontsize=8)
ax.set_ylim(-20, max(600, spreads[["FR-DE", "IT-DE", "ES-DE"]].max().max() + 20))
fig.text(0.01, 0.01, L["src2"], fontsize=7, color="grey")
fig.tight_layout()
fig.savefig(FIG / "spreads.png", dpi=150)

fig, ax = plt.subplots(figsize=(11, 3))
recent = spreads.loc["2019":, "FR-IT"]
ax.bar(recent.index, recent, width=25, color=np.where(recent > 0, "tab:red", "tab:blue"))
ax.axhline(0, color="grey", lw=0.6)
ax.set_title(L["fi"])
fig.tight_layout()
fig.savefig(FIG / "fr_minus_it.png", dpi=150)
if LANG != "en":
    print(f"French figures written to {FIG}")
    sys.exit()

# --- 3. DV01-neutral 2s10s steepener on today's curve ------------------------
y2, y10 = curve["2Y"].iloc[-1] / 100, curve["10Y"].iloc[-1] / 100
two, ten = (y2, y2, 2), (y10, y10, 10)  # par bonds at today's yields
ratio = bonds.dv01_neutral_ratio(two, ten)
notional_10 = 10_000_000
notional_2 = ratio * notional_10
dv01_10 = bonds.dv01(*ten) / 100 * notional_10
# Steepener = long 2y, short 10y: gains if 10y - 2y widens.
def pnl(d2_bp, d10_bp):
    p2 = (bonds.price(y2 + d2_bp / 1e4, y2, 2) - 100) / 100 * notional_2
    p10 = (bonds.price(y10 + d10_bp / 1e4, y10, 10) - 100) / 100 * notional_10
    return p2 - p10
scen = {
    "Parallel +50 bp": (50, 50),
    "Parallel −50 bp": (-50, -50),
    "Bull steepening (2y −30, 10y −10)": (-30, -10),
    "Bear steepening (2y +10, 10y +30)": (10, 30),
    "Bull flattening (2y −10, 10y −30)": (-10, -30),
}
scen_rows = "\n".join(f"| {k} | {pnl(*v):+,.0f} € |" for k, v in scen.items())

# --- Summary -----------------------------------------------------------------
table_now = pd.DataFrame({lab: curve.loc[d, MATURITIES] for lab, d in snapshots.items()}).round(2)
sp_table = pd.DataFrame({"latest (bp)": sl.round(0), "z-score vs 5y": zl.round(2)})
summary = f"""# Results (generated by analysis.py)

Data: AAA curve to {last:%d %b %Y}; 10y yields to {ty.index[-1]:%b %Y}.

## 1. Curve
{table_now.to_markdown()}

- 2s10s slope: **{slope_now:+.0f} bp** — higher than {slope_pct:.0%} of days since Sep 2004.
- Share of days with an inverted 2s10s since 2004: {inverted_share:.0%}.

## 2. 10y spreads ({ty.index[-1]:%b %Y})
{sp_table.to_markdown()}

10y yields: DE {ty['DE'].iloc[-1]:.2f} %, FR {ty['FR'].iloc[-1]:.2f} %, IT {ty['IT'].iloc[-1]:.2f} %, ES {ty['ES'].iloc[-1]:.2f} %.
{f"France has yielded more than Italy every month since **{first_cross:%b %Y}**." if first_cross is not None else "France yields less than Italy."}

## 3. DV01-neutral 2s10s steepener (par bonds at today's AAA yields: 2y {y2:.2%}, 10y {y10:.2%})
- Short €{notional_10/1e6:.0f}m 10y, long €{notional_2/1e6:.1f}m 2y (ratio {ratio:.2f}); DV01 of each leg ≈ €{dv01_10:,.0f} per bp.

| Scenario | P&L |
|---|---|
{scen_rows}

Sources: {', '.join(f'[{k}]({v})' for k, v in source_urls().items())}.
"""
(ROOT / "results/summary.md").write_text(summary)
print(summary)
