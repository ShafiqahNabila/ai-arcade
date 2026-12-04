from crewai.flow.flow import Flow, listen, or_, router, start
from pydantic import BaseModel, Field

import crew
import rules


class CookState(BaseModel):
    ingredients: list[str] = Field(default_factory=list)
    allergies: list[str] = Field(default_factory=list)
    servings: int = 2
    usable: list[str] = Field(default_factory=list)
    feedback: str = ""
    attempt: int = 0
    rounds: list[dict] = Field(default_factory=list)
    outcome: str = ""
    served: dict | None = None


class CookingFlow(Flow[CookState]):
    @start()
    def inspect_pantry(self):
        raise NotImplementedError

    @listen(or_(inspect_pantry, "redo"))
    def cook(self):
        raise NotImplementedError

    @router(cook)
    def check_and_judge(self, dish):
        raise NotImplementedError

    @listen("serve")
    def serve_dish(self):
        raise NotImplementedError

    @listen("refuse")
    def refuse_dish(self):
        raise NotImplementedError
