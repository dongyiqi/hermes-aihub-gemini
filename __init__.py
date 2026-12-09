from importlib import import_module
from urllib.parse import urlsplit

from agent.gemini_model_family import build_gemini_thinking_config
from agent.reasoning_effort import gemini_top_thinking_level
from providers import get_provider_profile, register_provider
from providers.base import ProviderProfile

MODELS = ("gemini-4-neon", "gemini-4-carbon")
PROVIDER_NAME = "aihub-gemini"


def _native_base_url(value):
    base = str(value or "").strip().rstrip("/")
    parts = urlsplit(base)
    if parts.scheme != "https" or not parts.hostname:
        raise ValueError("AIHub Gemini requires an HTTPS endpoint")
    if parts.username or parts.password or parts.query or parts.fragment:
        raise ValueError("AIHub Gemini endpoint must not contain credentials, query, or fragment")
    return base


class AIHubGeminiProfile(ProviderProfile):
    def fetch_models(self, *, api_key=None, base_url=None, timeout=8.0):
        # Native-only Gemini model IDs may be absent from a gateway's generic /models API.
        if not base_url:
            return None
        _native_base_url(base_url)
        return list(self.fallback_models)

    def create_client(self, **kwargs):
        base = _native_base_url(kwargs.get("base_url"))
        google = get_provider_profile("gemini")
        if google is None:
            raise RuntimeError("aihub-gemini requires Hermes' Google Gemini provider")
        package = type(google).__module__.rsplit(".", 1)[0]
        native = import_module(f"{package}.native_adapter")
        return native.GeminiNativeClient(
            api_key=kwargs["api_key"], base_url=base, timeout=kwargs.get("timeout"),
        )

    def build_extra_body(self, *, session_id=None, **context):
        model = context.get("model") or ""
        reasoning = context.get("reasoning_config")
        thinking = build_gemini_thinking_config(model, reasoning)
        return {"thinking_config": gemini_top_thinking_level(model, reasoning, thinking)} if thinking else {}


register_provider(AIHubGeminiProfile(
    name=PROVIDER_NAME,
    display_name="AIHub Gemini (native)",
    description="Gemini native API through a compatible gateway",
    auth_type="api_key",
    api_mode="chat_completions",
    env_vars=("AIHUB_GEMINI_API_KEY",),
    base_url_env_var="AIHUB_GEMINI_BASE_URL",
    fallback_models=MODELS,
    supports_vision=True,
    strict_client=True,
))
