import asyncio
import json
import random
import time

import fake_model
import guard
import recorder
import rules
from arcade import is_fake, llm_settings
from logs import log_event
from models import Answer, HostLine, Question

CONTESTANT_NAMES = ["rookie", "professor", "joker"]
SHARE_WRITER_SESSION = False
GIVEN = []
APP = "quiz"


def options_text(options):
    return "\n".join(f"{number}) {option}" for number, option in enumerate(options))


def panel_state(question, writer_state=None):
    state = {"question_text": question["question"], "options_text": options_text(question["options"])}
    if SHARE_WRITER_SESSION and writer_state:
        state = {**writer_state, **state}
    return state


async def _run(agent, state, step, request_id):
    from google.adk.runners import InMemoryRunner
    from google.genai import types
    runner = InMemoryRunner(agent=agent, app_name=APP)
    session = await runner.session_service.create_session(app_name=APP, user_id="quiz", state=state)
    started = time.time()
    message = types.Content(role="user", parts=[types.Part(text="Go.")])
    async for event in runner.run_async(user_id="quiz", session_id=session.id, new_message=message):
        usage = getattr(event, "usage_metadata", None)
        if usage:
            tokens_in, tokens_out = usage.prompt_token_count or 0, usage.candidates_token_count or 0
            recorder.record("quiz", f"{step}:{event.author}", started, tokens_in, tokens_out,
                            llm_settings()["LLM_MODEL"])
            log_event("info", "model_call", request_id, game="quiz", step=f"{step}:{event.author}", outcome="ok",
                      input_tokens=tokens_in, output_tokens=tokens_out,
                      latency_ms=int((time.time() - started) * 1000),
                      cost=recorder.cost_of(tokens_in, tokens_out))
    session = await runner.session_service.get_session(app_name=APP, user_id="quiz", session_id=session.id)
    return dict(session.state)


def run_agent(agent, state, step, request_id=None):
    return asyncio.run(asyncio.wait_for(_run(agent, state, step, request_id), guard.MODEL_TIMEOUT_SECONDS))


def _parse(value, shape):
    return guard.validate(value if not isinstance(value, str) else value, shape, "quiz")


def write_question(topic, round_number, request_id=None):
    for _ in range(rules.QUESTION_TRIES):
        try:
            if is_fake():
                started = time.time()
                draft = Question.model_validate(fake_model.fake_question(round_number))
                recorder.record("quiz", "question_writer", started, 80, 60, "fake")
                return draft, {"topic": topic, "question_writer": draft.model_dump()}
            from quiz_agents.agent import question_writer
            state = run_agent(question_writer(), {"topic": topic}, "write", request_id)
            draft = _parse(state.get("question_writer"), Question)
            if draft is not None and rules.sound_question(draft):
                return draft, state
        except Exception as error:
            log_event("warning", "question_failed", request_id, game="quiz", reason=type(error).__name__)
    return None, None


def _fake_panel(question):
    picks = {"rookie": random.randrange(4), "professor": fake_model.fake_belief(question["question"], question["options"]),
             "joker": 3}
    answers = {name: Answer(choice=choice, reason="That one feels right!") for name, choice in picks.items()}
    answers["fact_checker"] = Answer(choice=fake_model.fake_belief(question["question"], question["options"]),
                                     reason="Checked against the reference book.")
    host = HostLine.model_validate(json.loads(fake_model.fake_reply("quiz", "host")))
    for name in ["fact_checker", "host", *CONTESTANT_NAMES]:
        recorder.record("quiz", f"panel:{name}", time.time(), 90, 30, "fake")
    return answers, host


def ask_panel(question, writer_state=None, request_id=None):
    state = panel_state(question, writer_state)
    GIVEN.append(state)
    try:
        if is_fake():
            return _fake_panel(question)
        from quiz_agents.agent import panel
        result = run_agent(panel(), state, "panel", request_id)
        answers = {name: _parse(result.get(name), Answer) for name in ["fact_checker", *CONTESTANT_NAMES]}
        return answers, _parse(result.get("host"), HostLine)
    except Exception as error:
        log_event("warning", "panel_failed", request_id, game="quiz", reason=type(error).__name__)
        return {name: None for name in ["fact_checker", *CONTESTANT_NAMES]}, None
