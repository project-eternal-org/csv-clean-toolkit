#!/usr/bin/env python3
"""csv-clean-toolkit v0.1 — clean messy CSV files and summarize them.

Zero dependencies (Python 3.9+ standard library only).

What it does:
  - Reads CSV with utf-8-sig / utf-8 / gb18030 fallback (Excel exports).
  - Normalizes headers: trims whitespace, collapses inner spaces,
    makes duplicate/empty headers unique (col_1, name_2, ...).
  - Trims whitespace in every cell.
  - Drops fully-empty rows (default on).
  - Removes exact duplicate rows (default on, --keep-duplicates to disable).
  - Writes a cleaned CSV and a Markdown summary report: row counts,
    duplicates removed, per-column missing counts, and numeric
    min/max/mean for columns that parse as numbers.

Usage:
  python3 csvclean.py input.csv [-o cleaned.csv] [--report report.md]
                      [--keep-duplicates] [--keep-empty-rows]
"""
import argparse
import csv
import sys
from pathlib import Path


def read_csv(path):
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            with open(path, newline="", encoding=enc) as f:
                return list(csv.reader(f))
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"cannot decode {path} as utf-8 or gb18030")


def normalize_headers(headers):
    out, seen = [], {}
    for i, h in enumerate(headers):
        name = " ".join(str(h).split()) or f"col_{i + 1}"
        if name in seen:
            seen[name] += 1
            name = f"{name}_{seen[name]}"
        else:
            seen[name] = 1
        out.append(name)
    return out


def clean(rows, dedupe=True, drop_empty=True):
    if not rows:
        return [], {"rows_in": 0, "rows_out": 0, "dupes": 0, "empty": 0}
    header = normalize_headers(rows[0])
    width = len(header)
    stats = {"rows_in": len(rows) - 1, "dupes": 0, "empty": 0}
    seen, out = set(), []
    for raw in rows[1:]:
        cells = [str(c).strip() for c in raw]
        cells += [""] * (width - len(cells))
        cells = cells[:width]
        if drop_empty and all(c == "" for c in cells):
            stats["empty"] += 1
            continue
        key = tuple(cells)
        if dedupe and key in seen:
            stats["dupes"] += 1
            continue
        seen.add(key)
        out.append(cells)
    stats["rows_out"] = len(out)
    return [header] + out, stats


def report(rows, stats, source_name):
    header, data = rows[0], rows[1:]
    lines = [
        f"# CSV Clean Report — {source_name}",
        "",
        f"- Rows in: {stats['rows_in']}",
        f"- Rows out: {stats['rows_out']}",
        f"- Duplicate rows removed: {stats['dupes']}",
        f"- Empty rows removed: {stats['empty']}",
        f"- Columns: {len(header)}",
        "",
        "| Column | Missing | Numeric count | Min | Max | Mean |",
        "|---|---|---|---|---|---|",
    ]
    for idx, name in enumerate(header):
        vals = [r[idx] for r in data]
        missing = sum(1 for v in vals if v == "")
        nums = []
        for v in vals:
            try:
                nums.append(float(v.replace(",", "")))
            except ValueError:
                pass
        if nums:
            lines.append(
                f"| {name} | {missing} | {len(nums)} | {min(nums):g} | "
                f"{max(nums):g} | {sum(nums) / len(nums):.4g} |"
            )
        else:
            lines.append(f"| {name} | {missing} | 0 | - | - | - |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description="Clean a messy CSV and summarize it.")
    p.add_argument("input", help="input CSV file")
    p.add_argument("-o", "--output", help="cleaned CSV path (default: <input>_cleaned.csv)")
    p.add_argument("--report", help="Markdown report path (default: <input>_report.md)")
    p.add_argument("--keep-duplicates", action="store_true")
    p.add_argument("--keep-empty-rows", action="store_true")
    args = p.parse_args(argv)

    src = Path(args.input)
    if not src.is_file():
        raise SystemExit(f"input not found: {src}")
    out_path = Path(args.output) if args.output else src.with_name(src.stem + "_cleaned.csv")
    rep_path = Path(args.report) if args.report else src.with_name(src.stem + "_report.md")

    rows = read_csv(src)
    cleaned, stats = clean(rows, dedupe=not args.keep_duplicates,
                           drop_empty=not args.keep_empty_rows)
    if not cleaned:
        raise SystemExit("input has no header row")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(cleaned)
    rep_path.write_text(report(cleaned, stats, src.name), encoding="utf-8")
    print(f"cleaned: {out_path}  rows {stats['rows_in']} -> {stats['rows_out']} "
          f"(dupes {stats['dupes']}, empty {stats['empty']})")
    print(f"report:  {rep_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
