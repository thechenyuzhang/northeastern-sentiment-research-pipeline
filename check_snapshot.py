"""Verify the checked-in URL merge without loading config, models or APIs."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_table(name):
    by_url = {}
    count = 0
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        for count, row in enumerate(reader, 1):
            if not row.get("url", "").strip():
                raise ValueError(f"{name}: empty URL at data row {count}")
            # Mirror the production merge: a later record replaces an earlier one.
            by_url[row["url"]] = row
    if not by_url:
        raise ValueError(f"{name}: no rows")
    print(f"{name}: {count} rows, {len(by_url)} distinct URLs")
    return by_url, count


def main():
    raw, _ = read_table("articles_raw.csv")
    simple, _ = read_table("sentiment_simple.csv")
    comprehensive, _ = read_table("sentiment_comprehensive.csv")
    merged, count = read_table("final_results.csv")
    if count != len(merged) or merged.keys() != simple.keys() | comprehensive.keys():
        raise ValueError("Expected a single output row per URL in the analysis union")
    if raw.keys() != merged.keys():
        raise ValueError("Discovery and output URL sets differ")
    for index, (url, row) in enumerate(merged.items(), 1):
        for source, prefix in ((simple, "simple_"), (comprehensive, "comp_")):
            for key, value in source.get(url, {}).items():
                if key.startswith(prefix) and row.get(key) != value:
                    raise ValueError(f"Mismatch at output row {index}, column {key}")
    missing = sum(not r["simple_article_sentiment"].strip() for r in merged.values())
    print(f"Analysis fields match. Blank simple article labels: {missing}")


if __name__ == "__main__":
    main()
