#!/usr/bin/env python3
"""Plain-assert tests for csvclean.py (no pytest needed). Exit 0 = pass."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
TOOL = HERE / "csvclean.py"
SAMPLE = HERE / "sample_messy.csv"


def run(*args):
    r = subprocess.run([sys.executable, str(TOOL), *args],
                       capture_output=True, text=True)
    assert r.returncode == 0, f"tool failed: {r.stdout} {r.stderr}"
    return r.stdout


def main():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "cleaned.csv"
        rep = Path(td) / "report.md"
        stdout = run(str(SAMPLE), "-o", str(out), "--report", str(rep))
        rows = list(csv.reader(open(out, encoding="utf-8")))
        header, data = rows[0], rows[1:]
        # headers normalized: trimmed, duplicate 金额 made unique
        assert header == ["姓名", "城市", "金额", "金额_2", "备注"], header
        # 7 data rows in sample: 1 empty, 2 exact duplicates -> 4 out
        assert len(data) == 4, data
        # whitespace trimmed
        assert data[0] == ["张三", "北京", "100", "100", "first"], data[0]
        # missing-value row kept
        assert ["王五", "广州", "", "", "缺金额"] in data, data
        text = rep.read_text(encoding="utf-8")
        assert "Rows in: 7" in text and "Rows out: 4" in text, text
        assert "Duplicate rows removed: 2" in text, text
        assert "Empty rows removed: 1" in text, text
        assert "| 金额 | 1 | 3 | 100 | 300 | 200.2 |" in text, text
        # keep-duplicates flag
        out2 = Path(td) / "c2.csv"
        run(str(SAMPLE), "-o", str(out2), "--keep-duplicates",
            "--report", str(Path(td) / "r2.md"))
        rows2 = list(csv.reader(open(out2, encoding="utf-8")))
        assert len(rows2) - 1 == 6, rows2
        print("ALL TESTS PASSED")
        print(stdout.strip())


if __name__ == "__main__":
    main()
