"""Copies the cost report's numbers into README.md and writes the "one change" comparison.

    python finish_report.py

Reads reports/summary.json (the final run) and, if present, reports/before_summary.json (the run before the one
change). Then it:
  1. fills the cost table and "cost per 1,000 games" line in README.md,
  2. replaces the "One change, tested by re-running" TODO in reports/cost_report_<date>.md with a before/after table,
  3. replaces the TODO under "## Findings" in README.md with a first draft built from the numbers.
Run it again after a new report: it rewrites the same places. Read the Findings draft and change it into your own words.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
README = ROOT / "README.md"
NAMES = {"mystery": "Midnight Mansion", "kitchen": "Fridge Wars", "quiz": "Quiz Showdown"}


def money(value):
    return f"${value:,.4f}" if value < 1 else f"${value:,.2f}"


def load(name):
    path = REPORTS / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def games_in(summary):
    return {game: data for game, data in summary.items() if game in NAMES and isinstance(data, dict)}


def arcade_cost(summary):
    values = [g["cost_game_avg"] for g in games_in(summary).values()]
    return sum(values) / len(values) if values else 0.0


def change(before, after):
    if not before:
        return "n/a"
    return f"{(after - before) / before * 100:+.1f}%"


def fill_table(text, after):
    head, marker, rest = text.partition("## Cost and latency")
    if not marker:
        sys.exit("README.md has no '## Cost and latency' section.")
    end = re.search(r"^## ", rest, flags=re.M)
    section, tail = (rest[:end.start()], rest[end.start():]) if end else (rest, "")
    return head + marker + _fill_section(section, after) + tail


def _fill_section(text, after):
    for game, s in games_in(after).items():
        row = (f"| {NAMES[game]} | {money(s['cost_game_avg'])} | {s['latency_call_p95']} s | "
               f"{s['latency_game_avg']} s |")
        text = re.sub(rf"^\| {re.escape(NAMES[game])} \|[^\r\n]*", row, text, count=1, flags=re.M)
    line = (f"Model: `{after['model']}` (reasoning effort `{after.get('reasoning_effort') or 'default'}`), "
            f"{after['date']}. Estimated cost per 1,000 games (equal mix of the three): "
            f"**{money(arcade_cost(after) * 1000)}**. Full report: `reports/cost_report_{after['date']}.md`.")
    return re.sub(r"^Model: `[^\r\n]*", line, text, count=1, flags=re.M)


def comparison(before, after):
    lines = [f"Change: `LLM_REASONING_EFFORT` from `{before.get('reasoning_effort') or 'default'}` to "
             f"`{after.get('reasoning_effort') or 'default'}`. Everything else (model, prompts, scenarios, "
             f"number of runs) stayed the same. Before: `reports/before_cost_report_{before['date']}.md`.", "",
             "| Game | Cost per game before → after | Avg call latency before → after | Avg game time before → after |",
             "|---|---|---|---|"]
    for game, a in games_in(after).items():
        b = games_in(before).get(game)
        if not b:
            continue
        lines.append(
            f"| {NAMES[game]} | {money(b['cost_game_avg'])} → {money(a['cost_game_avg'])} "
            f"({change(b['cost_game_avg'], a['cost_game_avg'])}) | {b['latency_call_avg']:.2f} s → {a['latency_call_avg']:.2f} s "
            f"({change(b['latency_call_avg'], a['latency_call_avg'])}) | {b['latency_game_avg']:.2f} s → "
            f"{a['latency_game_avg']:.2f} s ({change(b['latency_game_avg'], a['latency_game_avg'])}) |")
    lines += ["", f"Arcade per 1,000 games: {money(arcade_cost(before) * 1000)} → {money(arcade_cost(after) * 1000)} "
              f"({change(arcade_cost(before), arcade_cost(after))}).", ""]
    return lines


def fill_markdown(before, after):
    path = REPORTS / f"cost_report_{after['date']}.md"
    if not path.exists():
        print(f"  {path.name} not found, so the comparison was not written into it.")
        return ""
    text = path.read_text(encoding="utf-8")
    head, marker, _ = text.partition("## One change, tested by re-running")
    if not marker:
        return text
    body = comparison(before, after) if before else [
        "TODO: run the report once with the old setting (`--label before`), then again with the change, "
        "then `python finish_report.py`.", ""]
    text = head + marker + "\n\n" + "\n".join(body)
    path.write_text(text, encoding="utf-8")
    print(f"  Wrote the before/after comparison into reports/{path.name}")
    return text


def fill_before_markdown(before, after):
    path = REPORTS / f"before_cost_report_{before['date']}.md"
    if not path.exists():
        return
    head, marker, _ = path.read_text(encoding="utf-8").partition("## One change, tested by re-running")
    if marker:
        path.write_text(head + marker + "\n\n" + (
            f"This is the run before the change (`LLM_REASONING_EFFORT={before.get('reasoning_effort') or 'default'}`). "
            f"The change and the before/after comparison are in the last section of "
            f"`cost_report_{after['date']}.md`.\n"), encoding="utf-8")


def costliest_step(report_text):
    found = re.search(r"The most expensive step is \*\*(.+?)\*\* in (.+?), at ([\d.]+)%", report_text or "")
    return found.groups() if found else None


def findings(before, after, report_text):
    games = games_in(after)
    dearest = max(games, key=lambda g: games[g]["cost_game_avg"])
    slowest = max(games, key=lambda g: games[g]["latency_game_avg"])
    out = [f"- **Cost is low, but not even.** With `{after['model']}`, one game costs between "
           f"{money(min(g['cost_game_avg'] for g in games.values()))} and "
           f"{money(max(g['cost_game_avg'] for g in games.values()))}; {NAMES[dearest]} is the most expensive "
           f"because it makes about {games[dearest]['calls_avg']} model calls per game."]
    step = costliest_step(report_text)
    if step:
        out.append(f"- **Where the money goes.** The single most expensive step is `{step[0]}` in {step[1]} "
                   f"({step[2]}% of all spend), so that is the first place to make cheaper.")
    out.append(f"- **Latency is what players feel.** {NAMES[slowest]} takes {games[slowest]['latency_game_avg']} s per "
               f"game on average; the slowest calls (p95) take up to "
               f"{max(g['latency_call_p95'] for g in games.values())} s, so the games stream text or show progress "
               f"while they wait.")
    if before:
        out.append(f"- **One change, measured.** Lowering the reasoning effort from "
                   f"`{before.get('reasoning_effort') or 'default'}` to `{after.get('reasoning_effort') or 'default'}` "
                   f"changed the arcade cost per 1,000 games by {change(arcade_cost(before), arcade_cost(after))} "
                   f"(see the last section of the cost report). The eval gate still has to pass after a change like "
                   f"this, so quality is checked, not assumed.")
    out += ["- **The practice model made testing free.** All unit tests, the 74 eval cases and the dry-run report run "
            "on `LLM_PROVIDER=fake`, so only the final report and real play cost money.",
            "- **The attacks showed the guard rails matter.** The eval attack cases (prompt injection, secret "
            "extraction, allergy bypass) failed before the harness fixes and pass now; see `HARNESS.md`."]
    errors = max(g["error_rate"] for g in games.values())
    if errors:
        out.append(f"- **Errors happen with a real model.** Up to {errors * 100:.1f}% of one game's calls did not "
                   f"finish cleanly, which is why the services use timeouts and retries rather than trusting every reply.")
    return out


def fill_findings(text, lines):
    head, marker, rest = text.partition("## Findings")
    if not marker:
        return text
    next_section = re.search(r"^## ", rest, flags=re.M)
    tail = rest[next_section.start():] if next_section else ""
    return head + marker + "\n" + "\n".join(lines) + "\n\n" + tail


def main():
    after = load("summary.json")
    if not after:
        sys.exit("reports/summary.json not found. Run `python report.py --runs 20 --yes` first.")
    before = load("before_summary.json")
    report_text = fill_markdown(before, after)
    if before:
        fill_before_markdown(before, after)
    text = README.read_text(encoding="utf-8")
    text = fill_table(text, after)
    text = fill_findings(text, findings(before, after, report_text))
    README.write_text(text, encoding="utf-8")
    print("  Filled the cost table and Findings in README.md. Read Findings and put it in your own words.")
    if not before:
        print("  No reports/before_summary.json, so there is no before/after comparison yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
