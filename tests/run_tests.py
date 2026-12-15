#!/usr/bin/env python3
"""
Runs every test in tests/cases against SEMANT and compares with tests/expected.

Usage (from the ex3 directory, after `make`):
    python3 tests/run_tests.py                 # all tests
    python3 tests/run_tests.py scopes arrays   # only categories whose name contains a word
    python3 tests/run_tests.py -v              # also print the source of failing tests
"""
import concurrent.futures
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent
CASES = ROOT / "cases"
EXPECTED = ROOT / "expected"
SEMANT = ROOT.parent / "SEMANT"


def run_one(case, outdir):
    rel = case.relative_to(CASES)
    out = pathlib.Path(outdir) / (str(rel).replace(os.sep, "__"))
    try:
        subprocess.run(["java", "-jar", str(SEMANT), str(case), str(out)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        got = out.read_text().strip() if out.exists() else "<no output file>"
    except subprocess.TimeoutExpired:
        got = "<timeout>"
    want = (EXPECTED / rel).read_text().strip()
    return rel, want, got


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    verbose = "-v" in sys.argv
    if not SEMANT.exists():
        sys.exit("SEMANT not found - run make first")
    cases = sorted(p for p in CASES.rglob("*.txt")
                   if not args or any(a in str(p.relative_to(CASES)) for a in args))
    failures = []
    per_cat = {}
    with tempfile.TemporaryDirectory() as outdir:
        with concurrent.futures.ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
            for rel, want, got in pool.map(lambda c: run_one(c, outdir), cases):
                cat = rel.parts[0]
                total, passed = per_cat.get(cat, (0, 0))
                per_cat[cat] = (total + 1, passed + (want == got))
                if want != got:
                    failures.append((rel, want, got))
    for rel, want, got in failures:
        print("FAIL %-75s expected %-11s got %s" % (rel.as_posix(), want, got))
        if verbose:
            for i, line in enumerate((CASES / rel).read_text().splitlines(), 1):
                print("    %3d  %s" % (i, line))
    print()
    for cat in sorted(per_cat):
        total, passed = per_cat[cat]
        print("  %-26s %4d / %-4d %s" % (cat, passed, total, "" if passed == total else "<-- %d failing" % (total - passed)))
    passed = len(cases) - len(failures)
    print("\n%d / %d passed" % (passed, len(cases)))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
