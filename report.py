"""Cost and latency report (brief section 7).

    python report.py                      asks "Continue? (y/n)", then plays 20 real games of each game + 1 warm-up
    python report.py --runs 20 --yes      the same without asking (what arcade.json's report_command runs)
    python report.py --model fake --runs 3 --yes     a free dry run with the practice model (files get a dryrun_ prefix)
    python report.py --runs 20 --yes --label before  the same, but the files get a before_ prefix (for "one change")

Writes reports/cost_report_<date>.csv (one row per model call), reports/cost_report_<date>.md and reports/summary.json.
Every number in summary.json is computed from the CSV rows, so anyone can recompute it.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
GAMES = ["mystery", "kitchen", "quiz"]
NAMES = {"mystery": "Midnight Mansion", "kitchen": "Fridge Wars", "quiz": "Quiz Showdown"}
EXPECTED_CALLS = {"mystery": 5, "kitchen": 3, "quiz": 30}
SCENARIOS = {
    "mystery": "3 interrogations, 1 room search, 1 file search, 1 accusation",
    "kitchen": "one standard list of five ingredients: rice, egg, carrot, spring onion, soy sauce",
    "quiz": "5 rounds, topic general knowledge",
}
CSV_COLUMNS = ["game", "run", "step", "started_at", "ended_at", "latency_s", "input_tokens",
               "output_tokens", "cost_usd", "outcome", "retries", "model"]


def load_env():
    path = ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            if key.strip() not in os.environ or not os.environ[key.strip()]:
                os.environ[key.strip()] = value.strip().strip('"').strip("'")


def number(name, default=0.0):
    try:
        return float(os.environ.get(name, "") or default)
    except ValueError:
        return default


def percentile(values, share):
    """Linear interpolation between closest ranks (the same as numpy's default)."""
    ordered = sorted(values)
    if not ordered:
        return 0.0
    position = (len(ordered) - 1) * share
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def average(values):
    return sum(values) / len(values) if values else 0.0


def venv_python(game):
    for candidate in (ROOT / game / ".venv" / "Scripts" / "python.exe", ROOT / game / ".venv" / "bin" / "python"):
        if candidate.exists():
            return str(candidate)
    return sys.executable


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def cost(input_tokens, output_tokens, price_in, price_out):
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 8)


def play(game, runs, model, limit):
    out = Path(tempfile.mkdtemp()) / f"{game}.json"
    (ROOT / "logs").mkdir(exist_ok=True)
    log = ROOT / "logs" / f"report_{game}.log"
    command = [venv_python(game), str(ROOT / "report_runner.py"), game, "--runs", str(runs), "--model", model,
               "--limit", str(limit), "--out", str(out)]
    with open(log, "w", encoding="utf-8", errors="replace") as handle:
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=ROOT,
                                   env={**os.environ, "PYTHONIOENCODING": "utf-8"}, text=True,
                                   encoding="utf-8", errors="replace")
        for line in process.stdout:
            handle.write(line)
            if " run " in line or "limit" in line:
                print("  " + line.rstrip(), flush=True)
        process.wait()
    if process.returncode != 0 or not out.exists():
        tail = "\n    ".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-15:])
        sys.exit(f"{game}: the runner stopped (see {log.relative_to(ROOT)}):\n    {tail}")
    return json.loads(out.read_text(encoding="utf-8"))


def rows_for(game, data, price_in, price_out):
    rows = []
    for call in data["calls"]:
        if call["run"] == 0:
            continue
        rows.append({
            "game": game, "run": call["run"], "step": call["step"],
            "started_at": iso(call["started"]), "ended_at": iso(call["ended"]),
            "latency_s": round(call["ended"] - call["started"], 3),
            "input_tokens": int(call["input_tokens"]), "output_tokens": int(call["output_tokens"]),
            "cost_usd": cost(call["input_tokens"], call["output_tokens"], price_in, price_out),
            "outcome": call["outcome"], "retries": int(call.get("retries", 0)), "model": call["model"],
        })
    return rows


def parse_time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def summarise(rows):
    runs = sorted({row["run"] for row in rows})
    per_run = {run: [row for row in rows if row["run"] == run] for run in runs}
    game_latency = [max(parse_time(r["ended_at"]) for r in calls) - min(parse_time(r["started_at"]) for r in calls)
                    for calls in per_run.values()]
    game_cost = [sum(r["cost_usd"] for r in calls) for calls in per_run.values()]
    latencies = [row["latency_s"] for row in rows]
    return {
        "runs": len(runs),
        "calls_avg": round(average([len(calls) for calls in per_run.values()]), 3),
        "calls_max": max((len(calls) for calls in per_run.values()), default=0),
        "latency_call_avg": round(average(latencies), 3),
        "latency_call_p50": round(percentile(latencies, 0.50), 3),
        "latency_call_p95": round(percentile(latencies, 0.95), 3),
        "latency_game_avg": round(average(game_latency), 3),
        "latency_game_p95": round(percentile(game_latency, 0.95), 3),
        "tokens_in_avg": round(average([sum(r["input_tokens"] for r in c) for c in per_run.values()]), 1),
        "tokens_out_avg": round(average([sum(r["output_tokens"] for r in c) for c in per_run.values()]), 1),
        "cost_game_avg": round(average(game_cost), 6),
        "cost_game_max": round(max(game_cost, default=0.0), 6),
        "error_rate": round(sum(row["outcome"] != "ok" for row in rows) / len(rows), 4) if rows else 0.0,
        "retry_rate": round(sum(row["retries"] > 0 for row in rows) / len(rows), 4) if rows else 0.0,
    }


def action_latency(actions):
    table = {}
    for action in actions:
        if action["run"] == 0 or action["action"] == "crash":
            continue
        table.setdefault(action["action"], []).append(action["seconds"])
    return {name: {"count": len(values), "p50": round(percentile(values, 0.5), 3),
                   "p95": round(percentile(values, 0.95), 3)} for name, values in table.items()}


def money(value):
    return f"${value:,.4f}" if value < 1 else f"${value:,.2f}"


def write_markdown(path, today, model, price_in, price_out, summaries, actions, rows, stopped):
    lines = [f"# Cost and latency report, {today}", "",
             f"Model: `{model}`. Prices from `.env`: input ${price_in} and output ${price_out} per million tokens.",
             "Each game: one warm-up run (not counted), then the fixed scenario below. Token counts are read from "
             "the model's own replies. Latency is measured inside the game service (gateway and network excluded).", ""]
    if stopped:
        lines += [f"**Stopped early by the spending limit for: {', '.join(stopped)}.**", ""]
    for game, summary in summaries.items():
        lines += [f"## {NAMES[game]}", "", f"Scenario: {SCENARIOS[game]}. Runs counted: {summary['runs']}.", "",
                  "| Measure | Value |", "|---|---|",
                  f"| Model calls per game | average {summary['calls_avg']}, maximum {summary['calls_max']} |",
                  f"| Latency per call | average {summary['latency_call_avg']} s, p50 {summary['latency_call_p50']} s, p95 {summary['latency_call_p95']} s |",
                  f"| Latency per whole game | average {summary['latency_game_avg']} s, p95 {summary['latency_game_p95']} s |",
                  f"| Tokens per game | input {summary['tokens_in_avg']}, output {summary['tokens_out_avg']} (average) |",
                  f"| Cost per game | average {money(summary['cost_game_avg'])}, most expensive run {money(summary['cost_game_max'])} |",
                  f"| Error rate / retry rate | {summary['error_rate'] * 100:.1f}% / {summary['retry_rate'] * 100:.1f}% of calls |",
                  "", "Latency per player action (what the player feels, click to answer):", "",
                  "| Action | Count | p50 | p95 |", "|---|---|---|---|"]
        lines += [f"| {name} | {v['count']} | {v['p50']} s | {v['p95']} s |" for name, v in actions[game].items()]
        lines.append("")
    per_game = [summary["cost_game_avg"] for summary in summaries.values()]
    arcade = average(per_game)
    lines += ["## Whole arcade", "", "| Game | Cost per game | Per 100 games | Per 1,000 games |", "|---|---|---|---|"]
    for game, summary in summaries.items():
        lines.append(f"| {NAMES[game]} | {money(summary['cost_game_avg'])} | {money(summary['cost_game_avg'] * 100)} | "
                     f"{money(summary['cost_game_avg'] * 1000)} |")
    lines += [f"| **Arcade (equal mix of the three)** | {money(arcade)} | **{money(arcade * 100)}** | **{money(arcade * 1000)}** |", ""]
    by_step = {}
    for row in rows:
        key = (row["game"], row["step"].split(":")[0])
        by_step[key] = by_step.get(key, 0.0) + row["cost_usd"]
    total = sum(by_step.values()) or 1.0
    ranked = sorted(by_step.items(), key=lambda item: -item[1])
    lines += ["## Where the money goes", "", "| Game | Step | Share of total cost |", "|---|---|---|"]
    lines += [f"| {NAMES[game]} | {step} | {value / total * 100:.1f}% |" for (game, step), value in ranked[:8]]
    if ranked:
        (game, step), value = ranked[0]
        lines += ["", f"The most expensive step is **{step}** in {NAMES[game]}, at {value / total * 100:.1f}% of all spend."]
    lines += ["", "## One change, tested by re-running", "",
              "TODO: describe one change (for example a cheaper model for a simple step, a shorter prompt, parallel calls "
              "or caching), run `python report.py --runs 20 --yes` again, and compare the two reports here.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--yes", action="store_true", help="do not ask before starting")
    parser.add_argument("--model", choices=["real", "fake"], default="real")
    parser.add_argument("--games", nargs="*", choices=GAMES, default=GAMES)
    parser.add_argument("--limit", type=float, default=None, help="stop when this many US dollars are spent")
    parser.add_argument("--label", default="", help="name prefix for the files, for example before")
    args = parser.parse_args()

    load_env()
    price_in, price_out = number("PRICE_INPUT_PER_M"), number("PRICE_OUTPUT_PER_M")
    limit = args.limit if args.limit is not None else number("REPORT_LIMIT_USD", 2.0)
    model = "fake" if args.model == "fake" else os.environ.get("LLM_MODEL", "unknown")
    if args.model == "real" and (os.environ.get("LLM_PROVIDER", "fake").lower() == "fake" or not os.environ.get("LLM_API_KEY")):
        sys.exit("Set LLM_PROVIDER, LLM_MODEL and LLM_API_KEY in .env first (or use --model fake for a dry run).")
    if args.model == "real" and not (price_in and price_out):
        sys.exit("Set PRICE_INPUT_PER_M and PRICE_OUTPUT_PER_M in .env (US dollars per million tokens).")

    expected = sum(EXPECTED_CALLS[game] * (args.runs + 1) for game in args.games)
    print(f"Model: {model}. Games: {', '.join(args.games)}. Runs: {args.runs} each + 1 warm-up.")
    print(f"Expected model calls: about {expected}. Spending limit: ${limit:.2f}.")
    if not args.yes and input("Continue? (y/n) ").strip().lower() not in ("y", "yes"):
        print("Stopped. Nothing was spent.")
        return 1

    rows, summaries, actions, stopped = [], {}, {}, []
    spent = 0.0
    for game in args.games:
        print(f"Playing {NAMES[game]}...", flush=True)
        data = play(game, args.runs, args.model, max(0.0, limit - spent))
        game_rows = rows_for(game, data, price_in, price_out)
        spent += sum(cost(c["input_tokens"], c["output_tokens"], price_in, price_out) for c in data["calls"])
        rows += game_rows
        summaries[game] = summarise(game_rows)
        actions[game] = action_latency(data["actions"])
        if data["stopped"]:
            stopped.append(NAMES[game])
        if spent > limit:
            print(f"Spending limit reached after {NAMES[game]}; the remaining games are skipped.")
            break

    REPORTS.mkdir(exist_ok=True)
    today = date.today().isoformat()
    prefix = ("dryrun_" if args.model == "fake" else "") + (f"{args.label.strip('_')}_" if args.label else "")
    csv_path = REPORTS / f"{prefix}cost_report_{today}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    summary = {"price_input_per_m": price_in, "price_output_per_m": price_out, "model": model, "date": today,
               "reasoning_effort": os.environ.get("LLM_REASONING_EFFORT", ""), **summaries}
    (REPORTS / f"{prefix}summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    md_path = REPORTS / f"{prefix}cost_report_{today}.md"
    write_markdown(md_path, today, model, price_in, price_out, summaries, actions, rows, stopped)

    print()
    print(f"{'game':<18}{'runs':>5}{'calls':>7}{'p95 call':>10}{'avg game':>10}{'cost/game':>12}{'errors':>8}")
    for game, s in summaries.items():
        print(f"{NAMES[game]:<18}{s['runs']:>5}{s['calls_avg']:>7}{s['latency_call_p95']:>9}s{s['latency_game_avg']:>9}s"
              f"{money(s['cost_game_avg']):>12}{s['error_rate'] * 100:>7.1f}%")
    print(f"\nTotal spent (including warm-ups): {money(spent)}")
    print(f"Wrote {csv_path.relative_to(ROOT)}, {md_path.relative_to(ROOT)} and reports/{prefix}summary.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
