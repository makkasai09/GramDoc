"""
test_all.py  —  GramDoc Master Test Runner
==========================================
Runs every test module in sequence and prints a final pass/fail report.
Usage:  python test_all.py
"""

import subprocess
import sys
import time

TEST_MODULES = [
    ("Part 2 — Models & OOP Pillars",          "test_models.py"),
    ("Part 3 — Repositories & Services",        "test_services.py"),
    ("Part 4 — Authentication",                 "test_auth.py"),
    ("Part 5 — Patients & Visits",              "test_patients_visits.py"),
    ("Part 6 — Medicine Inventory",             "test_inventory.py"),
    ("Part 7 — Dashboard & Referrals",          "test_dashboard_referrals.py"),
    ("Part 8 — Mobile Polish & CSV Export",     "test_mobile_and_export.py"),
    ("Part 9 — Appointments & Doctor Scoping",  "test_appointments_and_scoping.py"),
]

PASS = "✅  PASS"
FAIL = "❌  FAIL"

def run_test(label, filename):
    print(f"\n{'─'*60}")
    print(f"  Running: {label}")
    print(f"  File   : {filename}")
    print(f"{'─'*60}")
    start = time.time()
    result = subprocess.run(
        [sys.executable, filename],
        capture_output=False,        # let output print live
        text=True,
    )
    elapsed = time.time() - start
    ok = (result.returncode == 0)
    status = PASS if ok else FAIL
    print(f"\n  → {status}  ({elapsed:.1f}s)")
    return ok

def main():
    print("\n" + "=" * 60)
    print("  GramDoc — Master Test Runner")
    print("=" * 60)

    results = {}
    for label, filename in TEST_MODULES:
        results[label] = run_test(label, filename)

    # ── Summary Report ─────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  FINAL REPORT")
    print("=" * 60)
    passed = sum(results.values())
    total  = len(results)
    for label, ok in results.items():
        mark = "✅" if ok else "❌"
        print(f"  {mark}  {label}")
    print(f"\n  Result: {passed}/{total} test suites passed")
    if passed == total:
        print("  🎉  ALL TESTS PASSED — GramDoc is ready for demo!\n")
        sys.exit(0)
    else:
        print("  ⚠️   Some suites failed — check output above.\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
