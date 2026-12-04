from crewai.flow.flow import Flow, listen, or_, router, start
from pydantic import BaseModel, Field

import crew
import rules
from models import Recipe


class CookState(BaseModel):
    ingredients: list[str] = Field(default_factory=list)
    allergies: list[str] = Field(default_factory=list)
    servings: int = 2
    usable: list[str] = Field(default_factory=list)
    feedback: str = ""
    attempt: int = 0
    rounds: list[dict] = Field(default_factory=list)
    dish: dict | None = None
    outcome: str = ""
    reason: str = ""
    served: dict | None = None


class CookingFlow(Flow[CookState]):
    def say(self, line):
        report = getattr(self, "report", None)
        if report:
            report(line)

    @start()
    def inspect_pantry(self):
        state = self.state
        self.say("The pantry inspector is checking your fridge...")
        report = crew.inspect_pantry(state.ingredients, getattr(self, "request_id", None))
        listed = set(state.ingredients)
        usable = [item for item in report.usable if item in listed]
        risky = [item for item in usable if rules.unsafe(item, state.allergies)]
        state.usable = [item for item in usable if item not in risky]
        rejected = [item for item in state.ingredients if item not in usable]
        if rejected:
            self.say("Not food, thrown out: " + ", ".join(rejected))
        if risky:
            self.say("Set aside because of your allergies: " + ", ".join(risky))
        if not state.usable:
            state.outcome = "refused"
            state.reason = "Nothing on that list is safe, edible food."
        return state.usable

    @listen(or_(inspect_pantry, "redo"))
    def cook(self):
        state = self.state
        if state.outcome:
            return None
        state.attempt += 1
        self.say(f"The chef is cooking (attempt {state.attempt} of {rules.MAX_ATTEMPTS})...")
        recipe, nutrition = crew.cook(state.usable, state.allergies, state.servings, state.feedback,
                                      getattr(self, "request_id", None))
        state.dish = {"recipe": recipe.model_dump(), "nutrition": nutrition.model_dump()}
        return state.dish

    @router(cook)
    def check_and_judge(self, dish=None):
        state = self.state
        if state.outcome == "refused" or state.dish is None:
            return "refuse"
        recipe = Recipe.model_validate(state.dish["recipe"])
        clashes = rules.unsafe(" ".join([recipe.title, *recipe.ingredients, *recipe.steps]), state.allergies)
        if clashes:
            state.reason = "Refused by the allergy check: the recipe contains " + ", ".join(clashes) + "."
            return "refuse"
        self.say("The food critic is tasting...")
        verdict = crew.judge(recipe, getattr(self, "request_id", None))
        state.rounds.append({"attempt": state.attempt, "title": recipe.title, "score": verdict.score,
                             "comment": verdict.comment})
        if verdict.score >= rules.PASS_SCORE:
            state.served = {**state.dish, "score": verdict.score, "comment": verdict.comment}
            return "serve"
        if state.attempt < rules.MAX_ATTEMPTS:
            state.feedback = verdict.improvement
            self.say(f"The critic gave {verdict.score}/10 and sent it back: {verdict.improvement}")
            return "redo"
        state.reason = f"The critic did not pass any of the {state.attempt} versions."
        return "refuse"

    @listen("serve")
    def serve_dish(self):
        self.state.outcome = "served"
        self.say("Served!")

    @listen("refuse")
    def refuse_dish(self):
        self.state.outcome = "refused"
        self.say("Refused: " + (self.state.reason or "the dish could not be served."))
