"""Your RuleSmith level. Run it after you have scored both approaches:

    python harness/score.py runs/oneshot --suite check
    python harness/score.py runs/reflexion --suite check
    python harness/levels.py

Level 1 is the minimum delivery. Level 2 needs everything in Level 1. Mentors run the same checks on the private tests.
"""
from __future__ import annotations

import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def load(path: str) -> dict | None:
    p = os.path.join(ROOT, path)
    return json.load(open(p)) if os.path.exists(p) else None


def files(folder: str) -> int:
    return len(glob.glob(os.path.join(ROOT, folder, "RS-*.py")))


def main() -> int:
    one, ref = load("runs/oneshot/score_check.json"), load("runs/reflexion/score_check.json")
    one_p, ref_p = load("runs/oneshot/score_private.json"), load("runs/reflexion/score_private.json")   # mentors only
    traces = len(glob.glob(os.path.join(ROOT, "submission", "traces", "RS-*.json")))
    o, r = (one or {}).get("solved"), (ref or {}).get("solved")
    levels = [
        (1, "A working Reflexion loop (minimum delivery)", [
            (files("runs/oneshot") == 20 and one is not None, f"one-shot: 20 solutions scored ({files('runs/oneshot')} files, {'scored' if one else 'not scored'})"),
            (files("runs/reflexion") == 20 and ref is not None, f"Reflexion: 20 solutions scored ({files('runs/reflexion')} files, {'scored' if ref else 'not scored'})"),
            (r is not None and r >= 15, f"Reflexion solves at least 15 of 20 on the check tests ({r if r is not None else '-'})"),
            (traces >= 3, f"traces for at least 3 tasks in submission/traces/ ({traces})"),
        ]),
        (2, "Reflexion that beats one-shot", [
            (r is not None and r >= 18, f"Reflexion solves at least 18 of 20 on the check tests, beating the 17 baseline ({r if r is not None else '-'})"),
            (r is not None and o is not None and r > o, f"Reflexion solves more than one-shot ({r} vs {o})"),
            (os.path.exists(os.path.join(ROOT, "submission", "REPORT.md")), "submission/REPORT.md with the average of 3 runs per approach"),
        ] + ([(ref_p["solved"] > one_p["solved"], f"private tests (mentors): Reflexion {ref_p['solved']} vs one-shot {one_p['solved']}")] if ref_p and one_p else
             [(True, "private tests: mentors check that Reflexion also beats one-shot there")]),
        ),
    ]
    reached = 0
    for lv, name, items in levels:
        print(f"  Level {lv}: {name}")
        for ok, label in items:
            print(f"    [{'x' if ok else ' '}] {label}")
        if reached == lv - 1 and all(ok for ok, _ in items):
            reached = lv
    print(f"\n  Level reached: {reached} of 2" + ("   (Level 1 is the minimum delivery)" if reached == 0 else ""))
    json.dump({"level": reached, "oneshot_check": o, "reflexion_check": r, "traces": traces}, open(os.path.join(ROOT, "runs", "level.json"), "w"), indent=2) \
        if os.path.isdir(os.path.join(ROOT, "runs")) else None
    return 0


if __name__ == "__main__":
    sys.exit(main())
