import guard
from arcade import export_provider_key, llm_settings, provider_for, tuning

_llm = None


def get_llm():
    global _llm
    if _llm is None:
        export_provider_key()
        from crewai import LLM
        settings = llm_settings()
        options = {"model": f"{provider_for('litellm')}/{settings['LLM_MODEL']}",
                   "timeout": guard.MODEL_TIMEOUT_SECONDS, **tuning(0.7)}
        if settings["LLM_API_KEY"]:
            options["api_key"] = settings["LLM_API_KEY"]
        if settings["LLM_BASE_URL"]:
            options["base_url"] = settings["LLM_BASE_URL"]
        _llm = LLM(**options)
    return _llm
