"""Per-subject AI boundary. This package ships no network transport."""
from dataclasses import dataclass, field
from enum import Enum
from threading import Lock
from typing import Protocol
from urllib.parse import urlsplit


class Mode(Enum):
    FREE = "free"
    LOCAL = "local"
    CLOUD = "cloud"


TASKS = frozenset(("daily", "weekly", "research", "discovery", "plan", "vision", "chat"))
CLOUD = frozenset(("openai", "anthropic", "gemini", "deepseek", "openrouter", "compatible"))
CAPS = frozenset(("text", "structured", "tools", "vision", "reasoning", "streaming", "usage"))


@dataclass(frozen=True)
class Model:
    provider: str
    name: str
    mode: Mode
    capabilities: frozenset[str]
    context: int
    auth: str
    endpoint: str = ""
    max_micro_usd: int = 0
    resources_ok: bool = False

    def __post_init__(self):
        if not self.capabilities <= CAPS or self.context <= 0 or self.max_micro_usd < 0:
            raise ValueError("invalid model limits")
        url = urlsplit(self.endpoint)
        if url.username or url.password or url.query or url.fragment:
            raise ValueError("credentials forbidden in endpoint")
        if self.mode == Mode.LOCAL:
            if (self.provider not in ("ollama", "local-compatible") or self.max_micro_usd
                    or url.hostname not in ("127.0.0.1", "::1") or url.scheme not in ("http", "https")):
                raise ValueError("local endpoint required")
        elif (self.mode != Mode.CLOUD or self.provider not in CLOUD
              or self.auth not in ("api_key", "oauth")
              or (self.endpoint and (url.scheme != "https" or not url.hostname))):
            raise ValueError("invalid cloud configuration")


@dataclass(frozen=True)
class Settings:
    mode: Mode = Mode.FREE
    enabled: bool = False
    features: frozenset[str] = frozenset()
    automatic: frozenset[str] = frozenset()
    confirm: bool = True
    default: str = ""
    routes: dict[str, str] = field(default_factory=dict)
    fallback: str = ""
    allow_fallback: bool = False
    paid_fallback: bool = False
    requests: int = 0
    tokens: int = 0
    micro_usd: int = 0


@dataclass(frozen=True)
class Reply:
    # No plan mutation or arbitrary text crosses this mock boundary.
    action: str = "maintain"
    input_tokens: int | None = None
    output_tokens: int | None = None
    cached_tokens: int | None = None
    cost: int | None = None


class Provider(Protocol):
    model: Model

    def generate(self, task: str, limit: int) -> Reply: ...


class MockProvider:
    def __init__(self, model, reply=Reply(), error=None):
        self.model, self.reply, self.error = model, reply, error
        self.calls = []

    def generate(self, task, limit):
        self.calls.append((task, limit))
        if self.error:
            raise self.error
        return self.reply


@dataclass(frozen=True)
class Usage:
    timestamp: int
    provider: str
    model: str
    feature: str
    task_id: int
    input_tokens: int
    output_tokens: int
    cached_tokens: int | None
    estimated_micro_usd: int
    reported_micro_usd: int | None
    token_source: str
    status: str
    error: str | None


class Gateway:
    """One backend instance per authenticated subject. UTC daily limits."""
    def __init__(self, settings, providers, credential_ready):
        self.settings = settings
        self.providers = providers
        self.credential_ready = credential_ready
        self.ledger: list[Usage] = []
        self.lock = Lock()
        self.suspended = {}

    def invoke(self, task, required, now, *, scheduled=False, confirmed=False, manual=""):
        with self.lock:
            s = self.settings()
            if s.mode not in (Mode.LOCAL, Mode.CLOUD) or s.enabled is not True:
                return None, "AI_DISABLED"
            if task not in TASKS or task not in s.features:
                return None, "FEATURE_DENIED"
            if scheduled and (task not in s.automatic or s.confirm is not False):
                return None, "AUTOMATION_DENIED"
            if not scheduled and s.confirm is not False and confirmed is not True:
                return None, "CONFIRMATION_REQUIRED"
            key = manual or s.routes.get(task, s.default)
            for attempt in range(2):
                adapter = self.providers.get(key)
                if not adapter or adapter.model.mode != s.mode:
                    return None, "MODE_OR_MODEL"
                model = adapter.model
                if attempt and model.mode == Mode.CLOUD and s.paid_fallback is not True:
                    return None, "PAID_FALLBACK_DENIED"
                if s.mode == Mode.LOCAL and model.resources_ok is not True:
                    return None, "LOCAL_RESOURCES"
                needs = required | ({"vision"} if task == "vision" else {"text"})
                if not needs <= model.capabilities or model.context < 512:
                    return None, "CAPABILITY"
                if model.auth != "none" and not self.credential_ready(model.provider):
                    return None, "CREDENTIAL_REQUIRED"
                if model.provider in self.suspended:
                    return None, self.suspended[model.provider]
                today = [r for r in self.ledger if r.timestamp // 86400 == now // 86400]
                if len(today) >= s.requests:
                    return None, "REQUEST_LIMIT"
                if sum(r.input_tokens + r.output_tokens for r in today) + 512 > s.tokens:
                    return None, "TOKEN_LIMIT"
                if sum(r.reported_micro_usd if r.reported_micro_usd is not None
                       else r.estimated_micro_usd for r in today) + model.max_micro_usd > s.micro_usd:
                    return None, "COST_LIMIT"
                error = None
                reply = Reply()
                try:
                    result = adapter.generate(task, 512)
                    counts = (result.input_tokens, result.output_tokens, result.cached_tokens, result.cost)
                    if any(x is not None and (type(x) is not int or x < 0) for x in counts):
                        raise ValueError()
                    if (result.input_tokens is None) != (result.output_tokens is None):
                        raise ValueError()
                    reply = result
                    if ((reply.input_tokens or 0) + (reply.output_tokens or 0) > 512
                            or (reply.cost or 0) > model.max_micro_usd):
                        error = "LIMIT_EXCEEDED"
                except PermissionError:
                    error = "INVALID_KEY"
                except OverflowError:
                    error = "QUOTA"
                except Exception:
                    error = "PROVIDER_ERROR"
                estimated = reply.input_tokens is None
                self.ledger.append(Usage(now, model.provider, model.name, task, len(self.ledger)+1,
                    128 if estimated else reply.input_tokens, 384 if estimated else reply.output_tokens,
                    reply.cached_tokens, model.max_micro_usd, reply.cost,
                    "estimated" if estimated else "reported", "error" if error else "ok", error))
                if not error:
                    return reply.action, "AI_DRAFT"
                if error != "PROVIDER_ERROR":
                    self.suspended[model.provider] = error
                    return None, error
                if attempt or s.allow_fallback is not True or not s.fallback or s.fallback == key:
                    return None, error
                key = s.fallback

