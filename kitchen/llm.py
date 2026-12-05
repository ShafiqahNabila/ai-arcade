import guard
from arcade import export_provider_key, llm_settings, provider_for, tuning


def get_llm():
    """A new CrewAI LLM for every agent.

    CrewAI keeps a running token total on each LLM object, and a crew reports that total as its token usage. One
    shared LLM therefore made every crew report all tokens since the service started (and a two-agent crew counted
    them twice), so the cost report grew with every game. A fresh LLM per agent makes each crew report only its own
    calls. Creating one is cheap: it makes no network call.
    """
    export_provider_key()
    from crewai import LLM
    settings = llm_settings()
    options = {"model": f"{provider_for('litellm')}/{settings['LLM_MODEL']}",
               "timeout": guard.MODEL_TIMEOUT_SECONDS, **tuning(0.7)}
    if settings["LLM_API_KEY"]:
        options["api_key"] = settings["LLM_API_KEY"]
    if settings["LLM_BASE_URL"]:
        options["base_url"] = settings["LLM_BASE_URL"]
    return LLM(**options)
