import time

from sqlalchemy import ForeignKey, Index, String, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from db import Base, User

GAMES = ["mystery", "kitchen", "quiz"]
BOARD_SIZE = 10
CACHE_SECONDS = 30
RANKING = {
    "mystery": "Most cases solved, then fewest questions used on solved cases.",
    "kitchen": "Highest total critic score for served dishes, then fewest redos.",
    "quiz": "Most total points across finished games, then most games finished.",
}
COLUMNS = {
    "mystery": ["Cases solved", "Questions used"],
    "kitchen": ["Total critic score", "Redos"],
    "quiz": ["Points", "Games finished"],
}
_cache = {}


class Result(Base):
    __tablename__ = "results"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    game: Mapped[str] = mapped_column(String(10))
    game_ref: Mapped[str] = mapped_column(String(48), unique=True)
    outcome: Mapped[str] = mapped_column(String(10))
    points: Mapped[int]
    effort: Mapped[int]


Index("results_game_user", Result.game, Result.user_id)


def clear_cache():
    _cache.clear()


def record_result(db, user_id, game, game_ref, outcome, points, effort):
    if game not in GAMES:
        return False
    if db.scalar(select(Result.id).where(Result.game_ref == game_ref)) is not None:
        return False
    db.add(Result(user_id=user_id, game=game, game_ref=game_ref, outcome=outcome, points=points, effort=effort))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return False
    clear_cache()
    return True


def _totals(rows):
    players = {}
    for user_id, username, game_id, outcome, points, effort in rows:
        p = players.setdefault(user_id, {"user_id": user_id, "username": username, "game_id": game_id,
                                         "wins": 0, "points": 0, "effort": 0, "games": 0})
        p["games"] += 1
        if outcome in ("won", "served"):
            p["wins"] += 1
            p["effort"] += effort
        if outcome in ("served", "finished"):
            p["points"] += points
    return list(players.values())


def _sort_key(game):
    if game == "mystery":
        return lambda p: (-p["wins"], p["effort"], p["username"].lower())
    if game == "kitchen":
        return lambda p: (-p["points"], p["effort"], p["username"].lower())
    return lambda p: (-p["points"], -p["games"], p["username"].lower())


def _values(game, p):
    if game == "mystery":
        return [p["wins"], p["effort"]]
    if game == "kitchen":
        return [p["points"], p["effort"]]
    return [p["points"], p["games"]]


def _ranked(db, game):
    cached = _cache.get(game)
    if cached and cached[0] > time.time():
        return cached[1]
    rows = db.execute(
        select(User.id, User.username, User.game_id, Result.outcome, Result.points, Result.effort)
        .join(Result, Result.user_id == User.id)
        .where(Result.game == game)
    ).all()
    ranked = sorted(_totals(rows), key=_sort_key(game))
    for position, p in enumerate(ranked, start=1):
        p["rank"] = position
    _cache[game] = (time.time() + CACHE_SECONDS, ranked)
    return ranked


def _public(game, p):
    return {"rank": p["rank"], "username": p["username"], "game_id": p["game_id"], "values": _values(game, p)}


def board(db, game, player_id):
    ranked = _ranked(db, game)
    mine = next((p for p in ranked if p["user_id"] == player_id), None)
    return {
        "game": game,
        "rule": RANKING[game],
        "columns": COLUMNS[game],
        "top": [_public(game, p) for p in ranked[:BOARD_SIZE]],
        "you": _public(game, mine) if mine else None,
    }
