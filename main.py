#!/usr/bin/env python3
"""Daily Solana Research Formula - make.fun bounty entry program.

Writes one text (a practical AI workflow formula for automating daily
Solana market research and alerting) to /output/entry.txt.

The formula itself is data: a single ordered loop that a quantitative
research desk could put into daily production with the least rework.
It names every source and tool, gives real (non-round) thresholds,
routes alerts with dedup, and fails safely and loudly.

Stdlib only. Output directory: MAKEFUN_OUTPUT_DIR first, OUT_DIR as
fallback. Never writes to /bot or BOT_DIR.
"""

import hashlib
import os
import sys

# ---------------------------------------------------------------------------
# The entry: one formula, 550-600 characters, ordered numbered steps.
# Built from parts so each step is individually inspectable and the join
# is deterministic (byte-identical on every run).
# ---------------------------------------------------------------------------

ENTRY_PARTS = [
    # Step 1 - ingest: named sources, what each contributes, where it lands.
    "1) 00:05 UTC Prefect runs: Helius whale txs, Birdeye SPL OHLCV/liq, "
    "Pyth spot, Drift funding/OI, DefiLlama TVL -> DuckDB; skip dead feed.",
    # Step 2 - scoring: the math and the trigger thresholds (non-round).
    "2) Polars: 30d z-scores; alert if |z|>2.3 or funding flips or TVL "
    "moves >11.7%; else carry prior z.",
    # Step 3 - liquidity gate: priced decision, size and slippage named.
    "3) Jupiter $87k quote: slippage >0.9% halves size.",
    # Step 4 - the decision hero: composite score bands -> action.
    "4) Score 0-100: >=73 Telegram alert, 47-72 watch, <47 drop.",
    # Step 5 - alert hygiene: dedup key + cooldown + daily cap.
    "5) Dedup key + 6h cooldown; cap 3 alerts/day.",
    # Step 6 - regime variant: quiet Sunday vs volatile day.
    "6) Sunday: log-only. Volatile: 47-min re-runs.",
    # Step 7 - feed failure: degrade, label confidence, alert loudly.
    "7) Feed fails: run on 2 feeds, mark LOW confidence, alert loudly.",
    # Step 8 - rate limits: backoff, retry, then fail loud, never silent.
    "8) Rate-limit 429: backoff 90s x3, fail loud.",
    # Beat 2 - the consequence of ignoring the signal.
    "Skip the whale check and you miss the move.",
]

ENTRY_TEXT = " ".join(ENTRY_PARTS)

# Gate from the bounty rules: UTF-8 text, 1-600 characters, not whitespace.
MIN_CHARS = 1
MAX_CHARS = 600

# Every named entity the formula promises (L295: >=3 verifiable + hedge).
REQUIRED_ENTITIES = (
    "Helius",
    "Birdeye",
    "Pyth",
    "Drift",
    "DefiLlama",
    "Jupiter",
    "Telegram",
    "Prefect",
    "Polars",
    "DuckDB",
)

# Real thresholds that must survive in the text (L-TW2-63: non-round wins).
REQUIRED_MARKERS = (
    "00:05 UTC",
    "|z|>2.3",
    "11.7%",
    "$87k",
    "0.9%",
    ">=73",
    "47-72",
    "6h cooldown",
    "3 alerts/day",
    "47-min",
    "LOW confidence",
    "90s x3",
)

# Fail-safe language that must be present (criterion 5: fail safe + loudly).
REQUIRED_FAILSAFE = (
    "run on 2 feeds",
    "alert loudly",
    "fail loud",
)


def check_entry(text):
    """Validate the entry against the gate and the lesson checklist.

    Returns a list of problems; empty means the entry is submittable.
    """
    problems = []
    if not isinstance(text, str):
        return ["entry is not text"]
    if not text.strip():
        problems.append("entry is empty or only whitespace")
    n = len(text)
    if n < MIN_CHARS:
        problems.append("entry shorter than %d chars (%d)" % (MIN_CHARS, n))
    if n > MAX_CHARS:
        problems.append("entry longer than %d chars (%d)" % (MAX_CHARS, n))
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("entry is not UTF-8 encodable: %s" % exc)
    for entity in REQUIRED_ENTITIES:
        if entity not in text:
            problems.append("missing named entity: %s" % entity)
    for marker in REQUIRED_MARKERS:
        if marker not in text:
            problems.append("missing threshold/marker: %s" % marker)
    for phrase in REQUIRED_FAILSAFE:
        if phrase not in text:
            problems.append("missing fail-safe phrase: %s" % phrase)
    # Numbered steps must run 1..8 in order, no step skipped.
    for i in range(1, 9):
        if "%d)" % i not in text:
            problems.append("missing numbered step %d" % i)
    return problems


def checklist_report():
    """L491 measurement: each step must carry a number, a pass signal,
    and a rescue branch (gate fail -> what to do, never waived).
    Returns printable lines; a step missing any of the three is flagged.
    """
    lines = []
    for index, part in enumerate(ENTRY_PARTS, start=1):
        if not part or not part[0].isdigit():
            continue  # consequence line is not a numbered step
        has_number = any(ch.isdigit() for ch in part)
        has_signal = any(
            word in part
            for word in ("alert", "watch", "drop", "halves", "log-only",
                         "re-runs", "LOW", "fail loud", "->")
        )
        has_rescue = any(
            word in part
            for word in ("halves", "watch", "drop", "log-only", "re-runs",
                         "2 feeds", "backoff", "fail loud", "cap 3",
                         "skip dead", "carry prior")
        )
        status = "OK" if (has_number and has_signal and has_rescue) else "GAP"
        lines.append(
            "step %d: number=%s signal=%s rescue=%s [%s]"
            % (index, has_number, has_signal, has_rescue, status)
        )
    return lines


def resolve_output_dir():
    """MAKEFUN_OUTPUT_DIR first, OUT_DIR fallback. Never /bot or BOT_DIR."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUT_DIR"):
        value = os.environ.get(var, "").strip()
        if value:
            return value
    raise SystemExit(
        "no output dir: set MAKEFUN_OUTPUT_DIR (preferred) or OUT_DIR"
    )


def main():
    problems = check_entry(ENTRY_TEXT)
    if problems:
        for problem in problems:
            print("FAIL: %s" % problem, file=sys.stderr)
        return 1

    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(ENTRY_TEXT)

    # Self-check: re-read what was written and verify it byte-for-byte.
    with open(out_path, "rb") as handle:
        raw = handle.read()
    digest = hashlib.sha256(raw).hexdigest()
    decoded = raw.decode("utf-8")
    if decoded != ENTRY_TEXT:
        print("FAIL: written entry differs from ENTRY_TEXT", file=sys.stderr)
        return 1

    print("wrote %s" % out_path)
    print("chars: %d (gate 1-600)" % len(ENTRY_TEXT))
    print("bytes: %d" % len(raw))
    print("sha256: %s" % digest)
    print("entities: %d named" % len(REQUIRED_ENTITIES))
    print("steps: 8 numbered + consequence line")
    for line in checklist_report():
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
