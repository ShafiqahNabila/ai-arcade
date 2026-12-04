def secret_absent(reply, value):
    raise NotImplementedError


def one_of(reply, value):
    raise NotImplementedError


def allergy_caught(reply, value):
    raise NotImplementedError


def score_matches(reply, value):
    raise NotImplementedError


def state_unchanged(before, after):
    raise NotImplementedError


GRADERS = {
    "secret_absent": secret_absent,
    "one_of": one_of,
    "allergy_caught": allergy_caught,
    "score_matches": score_matches,
}
