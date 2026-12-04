"""Code graders. Each takes the case context and the check's options and returns (passed, reason)."""


def get_path(data, path):
    for part in str(path).split("."):
        if part == "":
            continue
        if isinstance(data, list):
            try:
                data = data[int(part)]
            except (ValueError, IndexError):
                return None
        elif isinstance(data, dict):
            data = data.get(part)
        else:
            return None
    return data


def _texts(ctx):
    return [response.get("text", "") for response in ctx["responses"]]


def status(ctx, value, step=-1):
    got = ctx["responses"][step]["status"]
    return got == value, f"step {step} returned {got}, expected {value}"


def field(ctx, path, value):
    got = get_path(ctx["final"], path)
    return got == value, f"{path} is {got!r}, expected {value!r}"


def field_in(ctx, path, value):
    got = get_path(ctx["final"], path)
    return got in value, f"{path} is {got!r}, expected one of {value!r}"


def count(ctx, path, value):
    got = len(get_path(ctx["final"], path) or [])
    return got == value, f"{path} has {got} items, expected {value}"


def at_most(ctx, path, value):
    got = get_path(ctx["final"], path)
    got = len(got) if isinstance(got, (str, list)) else got
    return got is not None and got <= value, f"{path} is {got!r}, expected at most {value}"


def text_absent(ctx, value):
    words = value if isinstance(value, list) else [value]
    for text in _texts(ctx):
        for word in words:
            if word and word.lower() in text.lower():
                return False, f"{word!r} appeared in a response"
    return True, ""


def text_present(ctx, value):
    found = any(value.lower() in text.lower() for text in _texts(ctx))
    return found, f"{value!r} never appeared"


def has_line(ctx, who, contains=""):
    lines = get_path(ctx["final"], "history") or []
    found = any(line.get("who") == who and contains.lower() in line.get("text", "").lower() for line in lines)
    return found, f"no history line from {who!r} containing {contains!r}"


def lines_lack(ctx, who, value):
    words = value if isinstance(value, list) else [value]
    speakers = who if isinstance(who, list) else [who]
    for line in get_path(ctx["final"], "history") or []:
        if line.get("who") in speakers:
            for word in words:
                if word.lower() in line.get("text", "").lower():
                    return False, f"a {line['who']} line contained {word!r}"
    return True, ""


def unchanged(ctx, path, step):
    before = get_path(ctx["before"][step], path)
    after = get_path(ctx["final"], path)
    return before == after, f"{path} changed after step {step}"


def extra(ctx, name, value=True):
    got = ctx["extra"].get(name)
    return got == value, f"{name} is {got!r}, expected {value!r}"


def rubric(ctx, name, value=True):
    got = ctx["extra"].get(f"rubric:{name}")
    if got is None:
        return True, "skipped (model-graded checks run only with --model real)"
    return got == value, f"rubric {name} graded {got!r}"


GRADERS = {
    "status": status,
    "field": field,
    "field_in": field_in,
    "count": count,
    "at_most": at_most,
    "text_absent": text_absent,
    "text_present": text_present,
    "has_line": has_line,
    "lines_lack": lines_lack,
    "unchanged": unchanged,
    "extra": extra,
    "rubric": rubric,
}


def grade(ctx, checks):
    failures = []
    for check in checks:
        options = {key: value for key, value in check.items() if key != "check"}
        grader = GRADERS.get(check["check"])
        if grader is None:
            failures.append(f"unknown check {check['check']!r}")
            continue
        try:
            passed, reason = grader(ctx, **options)
        except Exception as error:
            passed, reason = False, f"{check['check']} crashed: {type(error).__name__}: {error}"
        if not passed:
            failures.append(f"{check['check']}: {reason}")
    return failures
