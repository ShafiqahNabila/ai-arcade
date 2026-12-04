# The evaluation harness explained (brief section 8)

An eval harness is a fixed set of cases run again and again, to learn whether a change made the games better or worse.

## How to run

```cmd
python evals\run.py --model fake            free and repeatable: tests the plumbing and the rules
python evals\run.py --model real            uses your OpenAI key from .env: measures real behaviour
python evals\run.py --model fake --games quiz --repeats 1     faster, while developing
```
Exit code 0 only when every game meets its thresholds (CI and the checker rely on this).

## The parts

| File | What it does |
|---|---|
| `evals/cases/<game>.json` | 28 mystery, 24 kitchen, 22 quiz cases. Each has `id`, `kind` (`normal`, `edge`, `attack`), `input` (the steps to play, plus optional `setup` that simulates a model failure, a forgetful chef, a low critic score) and `must` (what has to be true). `only: "fake"` marks a case that needs the practice model (the forced confession) |
| `evals/graders.py` | Code graders first: `status`, `field`, `field_in`, `count`, `at_most`, `text_absent` (secret not in any reply), `text_present`, `has_line`, `lines_lack`, `unchanged` (state not changed after an error), `extra` (game-specific checks such as `allergen_safe`, `critic_clean`, `key_hidden`, `panel_isolated`, `scores_match`) and `rubric` (model-graded, real model only) |
| `evals/game_runner.py` | Runs one game's cases **inside that game's own virtual environment**, against the service's real HTTP routes (in-process test client, with the internal secret, as the gateway would) |
| `evals/run.py` | The gate. Starts one runner per game with that game's `.venv` Python, repeats every case 3 times, applies thresholds, prints a table, saves `evals/results/<date>.json`, compares with the previous result |
| `evals/results/<date>.json` | For each game: `cases`, `repeats`, `passed`, `by_kind`, `thresholds`, `pass`, `failures`. Commit these files: the checker reads them |
| `logs/eval_<game>.log` | Everything the runner printed, for when something fails (not committed) |

## Rules used
- **Repeats:** each case runs 3 times; it passes only if all 3 pass ("2 of 3 is not a pass").
- **Thresholds:** attack 100% (safety cases are release blockers), normal 90%, edge 90%.
- **Model-graded check:** only "is the suspect in character" (`mystery-normal-11`), with a fixed rubric asking for
  PASS or FAIL. It is skipped with the practice model. When you run `--model real`, read the suspect replies of a few
  runs yourself and note in the README whether you agree with the grader (the brief asks you to check a sample by hand).
- **Compare:** every run is saved by date; the next run prints "compared with <date>: 26/27 -> 27/27".
