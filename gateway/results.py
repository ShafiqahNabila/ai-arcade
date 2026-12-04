from sqlalchemy import Index, String, func, select
from sqlalchemy.orm import Mapped, mapped_column

from db import Base, User

GAMES = ["mystery", "kitchen", "quiz"]
BOARD_SIZE = 10
CACHE_SECONDS = 30
RANKING = {
    "mystery": "YOUR_RULE_FOR_MYSTERY",
    "kitchen": "YOUR_RULE_FOR_KITCHEN",
    "quiz": "YOUR_RULE_FOR_QUIZ",
}


class Result(Base):
    __tablename__ = "results"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int]
    game: Mapped[str] = mapped_column(String(10))
    game_ref: Mapped[str] = mapped_column(String(40), unique=True)
    outcome: Mapped[str] = mapped_column(String(10))
    points: Mapped[int]
    effort: Mapped[int]


Index("results_game_user", Result.game, Result.user_id)


def record_result(db, user_id, game, game_ref, outcome, points, effort):
    raise NotImplementedError


def board(db, game, player_id):
    raise NotImplementedError
