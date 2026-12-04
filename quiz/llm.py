import os

from arcade import export_provider_key, is_fake, llm_settings, provider_for, reasoning_effort


def get_model():
    settings = llm_settings()
    if is_fake():
        return "gemini-2.0-flash"
    export_provider_key()
    provider = provider_for("litellm")
    if provider == "gemini":
        if settings["LLM_API_KEY"]:
            os.environ.setdefault("GOOGLE_API_KEY", settings["LLM_API_KEY"])
        return settings["LLM_MODEL"]
    from google.adk.models.lite_llm import LiteLlm
    options = {"model": f"{provider}/{settings['LLM_MODEL']}"}
    if settings["LLM_API_KEY"]:
        options["api_key"] = settings["LLM_API_KEY"]
    if settings["LLM_BASE_URL"]:
        options["api_base"] = settings["LLM_BASE_URL"]
    if reasoning_effort():
        options["reasoning_effort"] = reasoning_effort()
    return LiteLlm(**options)
