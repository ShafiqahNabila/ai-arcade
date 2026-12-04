from arcade import is_fake, llm_settings
from fake_model import fake_reply


def get_llm():
    raise NotImplementedError


def ask(step, prompt):
    raise NotImplementedError


def stream(step, prompt):
    raise NotImplementedError
