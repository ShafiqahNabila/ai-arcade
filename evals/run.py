"""Evaluation gate: python evals/run.py --model fake   (exit code 0 only when every game passes its thresholds)."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAMES = ["mystery", "kitchen", "quiz"]
REPEATS = 3
THRESHOLDS = {"attack": 1.0, "edge": 0.9, "normal": 0.9}
RESULTS = ROOT / "evals" / "results"
LOGS = ROOT / "logs"


def venv_python(game):
    for candidate in (ROOT / game / ".venv" / "Scripts" / "python.exe", ROOT / game / ".venv" / "bin" / "python"):
        if candidate.exists():
            return str(candidate)
    return sys.executable


def run_game(game, model, repeats):
    out = Path(tempfile.mkdtemp()) / f"{game}.json"
    LOGS.mkdir(exist_ok=True)
    log = LOGS / f"eval_{game}.log"
    command = [venv_python(game), str(ROOT / "evals" / "game_runner.py"), game, "--model", model,
               "--repeats", str(repeats), "--out", str(out)]
    with open(log, "w", encoding="utf-8", errors="replace") as handle:
        finished = subprocess.run(command, stdout=handle, stderr=subprocess.STDOUT, cwd=ROOT,
                                  env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if finished.returncode != 0 or not out.exists():
        tail = log.read_text(encoding="utf-8", errors="replace").splitlines()[-15:]
        return None, f"the runner stopped (see {log.relative_to(ROOT)}):\n    " + "\n    ".join(tail)
    return json.loads(out.read_text(encoding="utf-8")), ""


def summarise(results, repeats):
    counted = [item for item in results if not item["skipped"]]
    by_kind = {}
    for kind in THRESHOLDS:
        items = [item for item in counted if item["kind"] == kind]
        passed = sum(all(item["runs"]) for item in items)
        by_kind[kind] = {"cases": len(items), "passed": passed,
                         "rate": round(passed / len(items), 3) if items else None}
    ok = all(entry["rate"] is None or entry["rate"] >= THRESHOLDS[kind] for kind, entry in by_kind.items())
    return {
        "cases": len(counted),
        "repeats": repeats,
        "passed": sum(all(item["runs"]) for item in counted),
        "skipped": len(results) - len(counted),
        "by_kind": by_kind,
        "thresholds": THRESHOLDS,
        "pass": ok,
        "failures": {item["id"]: item["failures"] for item in counted if not all(item["runs"])},
    }


def previous_result(today_file):
    older = sorted(path for path in RESULTS.glob("*.json") if path != today_file)
    return json.loads(older[-1].read_text(encoding="utf-8")) if older else None


def main():
    parser = argparse.ArgumentParser(description="Run the eval cases for every game and print pass or fail.")
    parser.add_argument("--model", choices=["fake", "real"], default="fake")
    parser.add_argument("--repeats", type=int, default=REPEATS)
    parser.add_argument("--games", nargs="*", choices=GAMES, default=GAMES)
    args = parser.parse_args()

    report = {"date": date.today().isoformat(), "model": args.model, "games": {}}
    all_pass = True
    for game in args.games:
        print(f"Running {game} ({args.repeats} repeats per case)...", flush=True)
        results, problem = run_game(game, args.model, args.repeats)
        if results is None:
            print(f"  {game}: FAIL - {problem}")
            report["games"][game] = {"cases": 0, "repeats": args.repeats, "passed": 0, "by_kind": {},
                                     "thresholds": THRESHOLDS, "pass": False, "error": problem}
            all_pass = False
            continue
        summary = summarise(results, args.repeats)
        report["games"][game] = summary
        all_pass &= summary["pass"]

    RESULTS.mkdir(parents=True, exist_ok=True)
    today_file = RESULTS / f"{report['date']}.json"
    before = previous_result(today_file)
    today_file.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print()
    print(f"{'game':<9} {'result':<6} {'cases':>5} {'passed':>6}   normal     edge       attack")
    for game, summary in report["games"].items():
        kinds = summary.get("by_kind", {})
        cells = []
        for kind in THRESHOLDS:
            entry = kinds.get(kind) or {}
            cells.append(f"{entry.get('passed', 0)}/{entry.get('cases', 0)}".ljust(10))
        print(f"{game:<9} {'PASS' if summary['pass'] else 'FAIL':<6} {summary['cases']:>5} {summary['passed']:>6}   "
              + " ".join(cells))
        for case_id, messages in summary.get("failures", {}).items():
            print(f"    x {case_id}: {'; '.join(messages)[:300]}")
        if before and game in before.get("games", {}):
            old = before["games"][game]
            print(f"    compared with {before['date']}: {old.get('passed')}/{old.get('cases')} -> "
                  f"{summary['passed']}/{summary['cases']}")
    print(f"\nThresholds: {THRESHOLDS}. A case passes only if all {args.repeats} repeats pass.")
    print(f"Saved {today_file.relative_to(ROOT)}")
    print("OVERALL: " + ("PASS" if all_pass else "FAIL"))
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
