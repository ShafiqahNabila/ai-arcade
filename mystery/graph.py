import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt


class GameState(TypedDict, total=False):
    turn: dict
    history: Annotated[list[dict], operator.add]
    clues: list[str]
    searched: list[str]
    questions_used: int
    tokens_used: int
    status: str


def say(who, text):
    return {"who": who, "text": text}


def suspect_prompt(suspect, state):
    raise NotImplementedError


def interrogate(state):
    raise NotImplementedError


def search_room(state):
    raise NotImplementedError


def consult_files(state):
    raise NotImplementedError


def confirm(state):
    raise NotImplementedError


def judge(state):
    raise NotImplementedError


def route(state):
    return {"ask": "interrogate", "search": "search_room", "files": "consult_files", "accuse": "confirm"}[state["turn"]["action"]]


def after_confirm(state):
    return "judge" if state["turn"]["confirmed"] else END


def build_graph(checkpointer):
    builder = StateGraph(GameState)
    for node in (interrogate, search_room, consult_files, confirm, judge):
        builder.add_node(node.__name__, node)
    builder.add_conditional_edges(START, route, ["interrogate", "search_room", "consult_files", "confirm"])
    builder.add_edge("interrogate", END)
    builder.add_edge("search_room", END)
    builder.add_edge("consult_files", END)
    builder.add_conditional_edges("confirm", after_confirm, ["judge", END])
    builder.add_edge("judge", END)
    return builder.compile(checkpointer=checkpointer)
