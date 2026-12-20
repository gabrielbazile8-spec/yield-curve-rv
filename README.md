# Euro-Area Yield Curve & Sovereign Spread Relative Value

*[Version française](README.fr.md)*

A small, tested Python project in two parts:
1. **Bond analytics**: price, yield, Macaulay and modified duration, convexity, DV01, and DV01-neutral hedge ratios. Every formula is checked against numerical derivatives (8 unit tests).
2. **Market analysis on official ECB data**: the shape of the euro-area curve, the 2s10s slope since 2004, 10-year sovereign spreads over Germany since 1999, and a DV01-neutral curve trade.

## 1. The curve has steepened, but the 2s10s slope is still flat by historical standards
![Curve and slope](figures/curve_and_slope.png)

| AAA spot rate | 17 Dec 2024 | 17 Dec 2025 | **17 Dec 2026** |
|---|---|---|---|
| 3M | 2.50 % | 1.94 % | **2.80 %** |
| 2Y | 1.99 % | 2.10 % | **2.97 %** |
| 10Y | 2.31 % | 2.95 % | **3.21 %** |
| 30Y | 2.37 % | 3.46 % | **3.60 %** |

- Short rates have risen by about 0.9 pt over the past year (2Y: 2.10 % → 2.97 %), long rates much less (30Y: +0.14 pt). That is consistent with the ECB raising its deposit rate from 2.00 % to 2.50 % in 2026, and to 2.75 % from 23 Dec 2026 (see my [ECB policy tracker](../ecb-policy-tracker)).
- **2s10s = +24 bp**: lower than on 83.5 % of days since Sep 2004. It was inverted on 7.9 % of days: almost all between late 2022 and Sep 2024, plus a few days in June 2008.

## 2. France now borrows at a higher rate than Italy
![Spreads](figures/spreads.png)
![France minus Italy](figures/fr_minus_it.png)

| 10y spread over Bund (Nov 2026) | bp | z-score vs last 5 years |
|---|---|---|
| France (OAT) | **152** | **+4.4** |
| Italy (BTP) | 120 | −0.5 |
| Spain (Bonos) | 59 | −0.9 |
| France − Italy | **+31** | +1.8 |

- The **OAT-Bund spread (152 bp) is the second-highest monthly value since the euro's launch in 1999.** Only November 2011 was higher (154 bp), at the height of the euro-area debt crisis. (Before the euro it was higher still, up to 191 bp in Jan 1990.)
- In 2011-2012 Italy paid up to 372 bp more than France. France first yielded more than Italy, by 1 to 4 bp, in **Dec 2025 – Feb 2026**: the first time in the data, which start in 1991 for Italy. It has done so again every month **since Aug 2026**, and the gap widened to **31 bp** in November.
- Italian and Spanish spreads are *below* their 5-year averages, so the move is specific to France, not a euro-area-wide risk-off. This analysis measures the repricing. It does not identify its cause.

## 3. A DV01-neutral 2s10s steepener
Bet on the **slope**, not the level: buy 2y, sell 10y, sized so that both legs have the same DV01 (par bonds at today's AAA yields).

- Short €10m 10y, long **€44.1m** 2y (ratio 4.41). Each leg has a DV01 of about €8,400 per bp.

| Scenario | P&L |
|---|---|
| Parallel +50 bp | −€7,471 |
| Parallel −50 bp | −€7,836 |
| Bull steepening (2y −30, 10y −10) | +€169,432 |
| Bear steepening (2y +10, 10y +30) | +€165,067 |
| Bull flattening (2y −10, 10y −30) | −€172,533 |

The trade is almost immune to parallel moves: about 20 bp of slope change matters 20 times more than a 50 bp shift in level. But it **loses in both parallel scenarios**: being short the 10y means being short **convexity**, which costs money on large moves in either direction. DV01 neutrality only holds for small moves.

## Data
- **AAA curve**: ECB, YC dataset, Svensson-model spot rates for AAA-rated euro-area central government bonds (daily, from Sep 2004).
- **10y yields**: ECB, IRS dataset, long-term interest rates for convergence purposes (monthly).
- Raw data are cached in `data/` so the results are reproducible. Run `--refresh` to update them.

## Limitations
- The 10y series are monthly averages, so intra-month peaks are smoothed out.
- The AAA curve is a fitted model (Svensson), not traded bonds. For the steepener, real trades would use specific bonds or futures (Schatz/Bund), with carry and roll-down left out here.
- Z-scores assume a stable 5-year distribution. Spreads have regime shifts (2011-12, 2022), so treat them as a description, not a probability.

## Reproduce
```bash
uv sync
uv run pytest -q                    # 8 tests
uv run python analysis.py           # uses cached data
uv run python analysis.py --refresh # downloads fresh data from the ECB
```
