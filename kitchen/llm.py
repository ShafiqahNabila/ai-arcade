import guard
from arcade import llm_settings, provider_for

_llm = None


def get_llm():
    global _llm
    if _llm is None:
        from crewai import LLM
        settings = llm_settings()
        options = {"model": f"{provider_for('litellm')}/{settings['LLM_MODEL']}", "temperature": 0.7,
                   "timeout": guard.MODEL_TIMEOUT_SECONDS}
        if settings["LLM_API_KEY"]:
            options["api_key"] = settings["LLM_API_KEY"]
        if settings["LLM_BASE_URL"]:
            options["base_url"] = settings["LLM_BASE_URL"]
        _llm = LLM(**options)
    return _llm
