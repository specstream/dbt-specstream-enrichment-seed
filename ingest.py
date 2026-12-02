"""Writes SpecStream ready lists as dbt seeds in seeds/, one CSV per dataset. Standard library only.

    python ingest.py --sample                         the 10 newest rows of each list, free, no key
    python ingest.py --max-cents 500 --since 2026-11-01    rows dated since then, up to $5 in all, with a key

A row costs 5 cents the first time your account takes it; a row it had comes again free.
--max-cents 0 prices the rows waiting in each list and writes nothing.
Column names become snake_case (Added by FMCSA -> added_by_fmcsa); row_id and row_date come first.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DATASETS = {
    "expiring_contracts": "/data/expiring-contracts/window/next-90-days",
    "form_d": "/data/form-d",
    "fda_510k": "/data/fda-clearances",
    "eu_tenders": "/data/tenders",
    "fmcsa_new_carriers": "/data/carriers/new",
}
SEEDS = Path(__file__).parent / "seeds"
USER_AGENT = "dbt-specstream-enrichment-seed/1.0"


def snake(label: str) -> str:
    return {"_id": "row_id", "_date": "row_date"}.get(label) or re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def get(path: str, params: dict, key: str | None = None) -> dict:
    base = os.environ.get("SPECSTREAM_API_BASE", "https://api.specstream.ai").rstrip("/")
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{base}{path}?{query}", headers=headers), timeout=90) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        with error:
            try:
                message = (json.load(error).get("error") or {}).get("message")
            except ValueError:
                message = error.reason
        raise SystemExit(f"{path}: HTTP {error.code}: {message}") from None


def sample(page: str) -> tuple[list[str], list[dict]]:
    data = get("/v1/data/lists/sample", {"page": page, "format": "json"})
    return ["_id", "_date", *data.get("columns", [])], data.get("rows") or []


def rows(page: str, key: str, max_cents: int, since: str | None) -> tuple[list[str], list[dict], int]:
    out, spent, cursor, columns = [], 0, None, []
    while True:
        budget = max_cents
        budget -= spent
        if budget <= 0:
            break
        data = get("/v1/data/lists/rows", {"page": page, "since": since, "limit": 1000, "cursor": cursor, "max_cents": budget}, key)
        columns = columns or ["_id", "_date", *data.get("columns", [])]
        out.extend(data.get("rows") or [])
        spent += int(data.get("price_cents") or 0) if data.get("charged_rows") else 0
        cursor = data.get("next_cursor")
        if not cursor:
            break
    return columns, out, spent


def write_seed(name: str, columns: list[str], found: list[dict]) -> Path:
    SEEDS.mkdir(exist_ok=True)
    path = SEEDS / f"specstream_{name}.csv"
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow([snake(c) for c in columns])
        for row in found:
            writer.writerow(["" if row.get(c) is None else row.get(c) for c in columns])
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sample", action="store_true", help="the 10 newest rows of each list, free, no key")
    parser.add_argument("--max-cents", type=int, default=0, help="the most to spend on rows, in all (0 prices only)")
    parser.add_argument("--since", help="rows dated on or after YYYY-MM-DD (default: the last 7 days)")
    parser.add_argument("--only", choices=sorted(DATASETS), action="append", help="one dataset (repeat for more)")
    args = parser.parse_args(argv)
    chosen = {k: v for k, v in DATASETS.items() if not args.only or k in args.only}
    key = os.environ.get("SPECSTREAM_API_KEY", "")
    if not args.sample and not key:
        raise SystemExit("Set SPECSTREAM_API_KEY (https://specstream.ai/workspace), or run with --sample for free rows.")
    budget = args.max_cents
    for name, page in chosen.items():
        if args.sample:
            columns, found = sample(page)
            write_seed(name, columns, found)
            print(f"{name:20} {len(found):>6} sample rows -> seeds/specstream_{name}.csv")
            continue
        if budget <= 0:
            priced = get("/v1/data/lists/rows", {"page": page, "since": args.since, "max_cents": 0}, key)
            print(f"{name:20} {priced.get('new_rows_waiting')} new rows waiting, {priced.get('price_cents_all')} cents for all")
            continue
        columns, found, spent = rows(page, key, budget, args.since)
        budget -= spent
        write_seed(name, columns, found)
        print(f"{name:20} {len(found):>6} rows, {spent} cents -> seeds/specstream_{name}.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
