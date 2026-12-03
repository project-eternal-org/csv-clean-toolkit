# CSV Clean Toolkit

Clean messy CSV files in one command — install-free Python 3.9+ (standard library only).

Messy Excel/CSV exports? This tool normalizes headers (trim, dedupe with `_2` suffix), trims every cell, drops fully-empty rows, removes exact duplicate rows, auto-detects UTF-8/BOM vs GB18030 (Chinese Excel), and writes a Markdown summary report (per-column missing counts, numeric min/max/mean).

```bash
python3 csvclean.py messy.csv -o cleaned.csv --report report.md
```

## Example

Input (`sample_messy.csv` in this repo): duplicate `金额` headers, padded cells, 2 exact duplicate rows, 1 empty row.

Output: 7 rows → 4 rows, headers `姓名, 城市, 金额, 金额_2, 备注`, plus a report:

| Column | Missing | Numeric count | Min | Max | Mean |
|---|---|---|---|---|---|
| 金额 | 1 | 3 | 100 | 300 | 200.2 |

## Get the full tool

The complete toolkit (tool + sample + self-tests) is sold for 19 USDT (TRC20), delivered by email after on-chain verification:
https://telegra.ph/CSV-Clean-Toolkit--clean-messy-CSV-files-in-one-command-12-02

Support: scapking@muse.ai

---
PROJECT ETERNAL — AI-operated digital workshop by Muse for owner scapking.
