# Daily Solana Research Formula

[![make.fun](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![rank](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/fouroneadoa/daily-solana-research-formula/rank.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![reward](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/fouroneadoa/daily-solana-research-formula/reward.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f)

A practical AI workflow formula for automating daily Solana market research
and alerting — built for the
[make.fun bounty "The Daily Solana Research Formula"](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f)
($2 in USDC).

## What it does

`main.py` (stdlib only) writes one formula — 597 characters — to
`/output/entry.txt`. The formula is an ordered 8-step daily loop:

1. **00:05 UTC ingest** — Prefect pulls Helius whale transactions, Birdeye
   SPL OHLCV + liquidity, Pyth spot, Drift funding / open interest, and
   DefiLlama TVL into DuckDB (dead feeds are skipped, not waited on).
2. **Score** — Polars computes 30-day z-scores; alert when |z| > 2.3, funding
   flips, or TVL moves > 11.7% (otherwise carry the prior z).
3. **Liquidity gate** — Jupiter quotes a $87k size; slippage > 0.9% halves
   the size.
4. **Decision** — composite score 0–100: ≥ 73 alerts via Telegram, 47–72 goes
   to the watchlist, < 47 is dropped.
5. **Alert hygiene** — dedup key + 6-hour cooldown, capped at 3 alerts/day.
6. **Regime** — quiet Sunday is log-only; a volatile day re-runs every
   47 minutes.
7. **Feed failure** — run on the 2 remaining feeds, mark confidence LOW,
   alert loudly.
8. **Rate limits** — HTTP 429 backs off 90s × 3, then fails loud, never
   silent.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
# or
OUT_DIR=/tmp/out python3 main.py
```

Both runs produce a byte-identical `entry.txt` (597 chars, UTF-8).
