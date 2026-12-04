import time

import guard
import recorder
from arcade import export_provider_key, is_fake, llm_settings, provider_for, tuning
from fake_model import fake_reply
from logs import log_event, timed_model_call

PROMPTS = []
_llm = None


def get_llm():
    global _llm
    if _llm is None:
        export_provider_key()
        from langchain.chat_models import init_chat_model
        settings = llm_settings()
        provider = provider_for("langchain")
        options = {"model": settings["LLM_MODEL"], "model_provider": provider,
                   "timeout": guard.MODEL_TIMEOUT_SECONDS, "max_retries": 1, **tuning(0.7)}
        if settings["LLM_API_KEY"]:
            options["api_key"] = settings["LLM_API_KEY"]
        if settings["LLM_BASE_URL"]:
            options["base_url"] = settings["LLM_BASE_URL"]
        if provider == "openai":
            options["stream_usage"] = True
        _llm = init_chat_model(**options)
    return _llm


def _text(content):
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") for part in content if isinstance(part, dict))


def _estimate(text):
    return max(1, len(text) // 4)


def ask(step, prompt, request_id=None):
    PROMPTS.append(prompt)

    def call():
        if is_fake():
            text = fake_reply("mystery", step)
            return text, _estimate(prompt), _estimate(text), "fake"
        reply = get_llm().invoke(prompt)
        usage = getattr(reply, "usage_metadata", None) or {}
        return _text(reply.content), usage.get("input_tokens", 0), usage.get("output_tokens", 0), llm_settings()["LLM_MODEL"]

    return timed_model_call("mystery", step, request_id, call)


def stream(step, prompt, request_id=None, usage=None):
    PROMPTS.append(prompt)
    usage = usage if usage is not None else {}
    started = time.time()
    model = "fake" if is_fake() else llm_settings()["LLM_MODEL"]
    pieces = []
    try:
        if is_fake():
            for word in fake_reply("mystery", step).split(" "):
                pieces.append(word + " ")
                yield word + " "
            usage.update(input_tokens=_estimate(prompt), output_tokens=_estimate("".join(pieces)))
        else:
            total = None
            for chunk in get_llm().stream(prompt):
                total = chunk if total is None else total + chunk
                text = _text(chunk.content)
                if text:
                    pieces.append(text)
                    yield text
            counted = (getattr(total, "usage_metadata", None) or {}) if total is not None else {}
            usage.update(input_tokens=counted.get("input_tokens", 0), output_tokens=counted.get("output_tokens", 0))
    except Exception as error:
        recorder.record("mystery", step, started, 0, 0, model, outcome="error")
        log_event("error", "model_call", request_id, game="mystery", step=step, outcome="error",
                  reason=type(error).__name__)
        raise
    recorder.record("mystery", step, started, usage["input_tokens"], usage["output_tokens"], model)
    log_event("info", "model_call", request_id, game="mystery", step=step, outcome="ok", model=model,
              input_tokens=usage["input_tokens"], output_tokens=usage["output_tokens"],
              latency_ms=int((time.time() - started) * 1000),
              cost=recorder.cost_of(usage["input_tokens"], usage["output_tokens"]))
