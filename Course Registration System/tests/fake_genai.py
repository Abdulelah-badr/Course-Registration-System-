"""A small offline stand-in for the google-genai SDK, so agent tests run without
an API key or internet. It records what agent.py hands to the SDK (model, system
prompt, tools, history) and can simulate a busy model (503/429)."""
import sys
import types as _pytypes
from types import SimpleNamespace


class APIError(Exception):
    def __init__(self, code: int, message: str = ""):
        super().__init__(message or f"HTTP {code}")
        self.code = code


class _Options:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class HttpOptions(_Options): pass
class HttpRetryOptions(_Options): pass
class GenerateContentConfig(_Options): pass


class FakeChat:
    def __init__(self, client, model, config, history):
        self.client, self.model, self.config = client, model, config
        self.history = list(history or [])

    def send_message(self, message):
        code = self.client.failing_models.get(self.model)
        if code:
            raise APIError(code)
        self.history.append(("user", message))
        reply = f"[{self.model}] reply to: {message}"
        self.history.append(("model", reply))
        return SimpleNamespace(text=reply)

    def get_history(self):
        return list(self.history)


class _Chats:
    def __init__(self, client):
        self.client = client
        self.created = []  # every chats.create(...) call, in order

    def create(self, model, config, history=None):
        chat = FakeChat(self.client, model, config, history)
        self.created.append(chat)
        return chat


class Client:
    last = None  # the most recently created client

    def __init__(self, api_key, http_options=None):
        self.api_key, self.http_options = api_key, http_options
        self.failing_models = {}  # model name -> HTTP code to raise
        self.chats = _Chats(self)
        Client.last = self


def install():
    """Make `from google import genai` and `from google.genai import errors, types`
    resolve to this fake. Call before importing agent."""
    if "google.genai" in sys.modules and getattr(sys.modules["google.genai"], "Client", None) is Client:
        return sys.modules["google.genai"]  # already installed by another test module
    genai = _pytypes.ModuleType("google.genai")
    errors = _pytypes.ModuleType("google.genai.errors")
    gtypes = _pytypes.ModuleType("google.genai.types")
    errors.APIError = APIError
    gtypes.HttpOptions, gtypes.HttpRetryOptions = HttpOptions, HttpRetryOptions
    gtypes.GenerateContentConfig = GenerateContentConfig
    genai.Client, genai.errors, genai.types = Client, errors, gtypes

    google = sys.modules.get("google")
    if google is None:
        google = _pytypes.ModuleType("google")
        google.__path__ = []
        sys.modules["google"] = google
    google.genai = genai
    sys.modules.update({"google.genai": genai, "google.genai.errors": errors,
                        "google.genai.types": gtypes})
    sys.modules.pop("agent", None)  # force agent.py to import against the fake
    return genai
