from crewai import Agent, Crew, Process, Task

from llm import get_llm
from models import Nutrition, PantryReport, Recipe, Verdict


def agent(role, goal, backstory):
    return Agent(role=role, goal=goal, backstory=backstory, llm=get_llm(),
                 allow_delegation=False, verbose=False, max_iter=3)


def task(worker, description, shape, context=None):
    raise NotImplementedError


def run(tasks, shapes, tries=2):
    raise NotImplementedError


def inspect_pantry(ingredients):
    raise NotImplementedError


def cook(ingredients, allergies, servings, feedback):
    raise NotImplementedError


def judge(recipe):
    raise NotImplementedError
