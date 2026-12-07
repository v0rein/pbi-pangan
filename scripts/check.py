"""Prove DAX measures against DuckDB.

DAX answers are captured from the live model first:
    node scripts/mcp.mjs --capture scripts/dax_checks.json checks/dax_results.csv
then this script recomputes each with DuckDB over data/ and compares.
Exit 1 on any mismatch or missing result.
"""
import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
TOL = {"count": 0, "avg": 1.0, "frac": 1e-6}  # counts exact, averages 1 IDR, fractions 1e-6


def load_dax(path):
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        name, _, value = line.partition(",")  # values may use a decimal comma (id-ID locale)
        out[name] = value.strip()
    return out


def to_num(s):
    return float(s.replace(",", "."))


def main():
    checks = json.loads((ROOT / "scripts/dax_checks.json").read_text(encoding="utf-8"))
    dax = load_dax(ROOT / "checks/dax_results.csv")
    if not checks:
        print("FAIL: no checks defined")
        return 1
    if not dax:
        print("FAIL: checks/dax_results.csv is empty; run the --capture step first")
        return 1
    con = duckdb.connect()
    fails = 0
    for c in checks:
        name, kind = c["name"], c["kind"]
        got = dax.get(name)
        if got is None or got == "ERROR":
            print(f"FAIL {name}: no DAX result ({got})")
            fails += 1
            continue
        if kind == "str":
            want = con.execute(c["sql"].replace("'data/", f"'{(ROOT / 'data').as_posix()}/")).fetchall()[0][0]
            ok = got == str(want)
            print(f"{'OK  ' if ok else 'FAIL'} {name}: dax={got!r} duckdb={want!r}")
            fails += not ok
            continue
        if kind == "blank":
            ok = got == ""
            print(f"{'OK  ' if ok else 'FAIL'} {name}: dax={got!r} expected blank")
            fails += not ok
            continue
        want = con.execute(c["sql"].replace("'data/", f"'{(ROOT / 'data').as_posix()}/")).fetchall()[0][0]
        if got == "" or want is None:
            print(f"FAIL {name}: dax={got!r} duckdb={want!r}")
            fails += 1
            continue
        diff = abs(to_num(got) - float(want))
        ok = diff <= TOL[kind]
        print(f"{'OK  ' if ok else 'FAIL'} {name}: dax={to_num(got):.6f} duckdb={float(want):.6f} diff={diff:.2e}")
        fails += not ok
    print(f"\n{len(checks) - fails}/{len(checks)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
