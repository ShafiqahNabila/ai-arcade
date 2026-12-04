from google.adk.agents import LlmAgent
from google.adk.workflow import START, JoinNode, Workflow
from google.genai import types

from llm import get_model
from models import Answer, HostLine, Question

CONTESTANTS = {
    "rookie": "YOUR_PERSONA_ONE",
    "professor": "YOUR_PERSONA_TWO",
    "joker": "YOUR_PERSONA_THREE",
}
TEMPERATURES = {"fact_checker": 0.0, "host": 0.9, "rookie": 0.7, "professor": 0.1, "joker": 0.7}


def agent(name, instruction, shape, temperature):
    return LlmAgent(name=name, model=get_model(), instruction=instruction, output_schema=shape,
                    output_key=name, include_contents="none",
                    generate_content_config=types.GenerateContentConfig(temperature=temperature))


def question_writer():
    raise NotImplementedError


def panel():
    raise NotImplementedError


root_agent = panel()
