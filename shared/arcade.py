import hmac
import os

from dotenv import load_dotenv
from fastapi import Header, HTTPException

load_dotenv()

DEFAULTS = {"LLM_PROVIDER": "fake", "LLM_MODEL": "fake", "LLM_API_KEY": "", "LLM_BASE_URL": ""}
PROVIDER_NAMES = {
    "langchain": {"gemini": "google_genai", "google": "google_genai"},
    "litellm": {"google_genai": "gemini", "google": "gemini"},
}


def setting(name, default=None):
    value = os.environ.get(name, "").strip()
    if value:
        return value
    if default is None:
        raise RuntimeError(f"{name} is not set. Add it to .env")
    return default


def llm_settings():
    return {name: setting(name, default) for name, default in DEFAULTS.items()}


def is_fake():
    return llm_settings()["LLM_PROVIDER"].lower() == "fake"


PROVIDER_KEY_NAMES = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY",
                      "gemini": "GEMINI_API_KEY", "google_genai": "GOOGLE_API_KEY"}


def export_provider_key():
    settings = llm_settings()
    name = PROVIDER_KEY_NAMES.get(settings["LLM_PROVIDER"].lower())
    if name and settings["LLM_API_KEY"]:
        os.environ[name] = settings["LLM_API_KEY"]


def sends_temperature():
    return setting("LLM_SEND_TEMPERATURE", "true").lower() == "true"


def reasoning_effort():
    return setting("LLM_REASONING_EFFORT", "")


def tuning(temperature):
    options = {}
    if sends_temperature():
        options["temperature"] = temperature
    if reasoning_effort():
        options["reasoning_effort"] = reasoning_effort()
    return options


def provider_for(framework):
    provider = llm_settings()["LLM_PROVIDER"].lower()
    return PROVIDER_NAMES.get(framework, {}).get(provider, provider)


def from_gateway(x_internal_secret: str = Header(default=""), x_player_id: str = Header(default="")):
    if not hmac.compare_digest(x_internal_secret, setting("INTERNAL_SECRET")) or not x_player_id:
        raise HTTPException(403, "Only the gateway may call this.")
    return x_player_id


def request_id(x_request_id: str = Header(default="")):
    return x_request_id[:40] or None
