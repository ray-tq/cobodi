"""Skill metadata and local-first execution for a single backend subject."""
from dataclasses import dataclass
from math import isfinite
from typing import Literal
from .models import Mode
from .analytics import Analysis, Specification
from .metrics import METRICS
from .policy import Snapshot, revalidate, VERSION


@dataclass(frozen=True)
class Skill:
    skill_id: str
    version: str
    execution: Literal["code", "knowledge", "ai"]
    input_schema: str
    output_schema: str
    dependencies: tuple[str, ...]
    capabilities: frozenset[str]
    requires_ai: bool
    modes: tuple[Mode, ...]
    safety: str
    acceptance: tuple[str, ...]
    implemented: bool
    analysis: Specification | None = None


REGISTRY = {}
for kind, names in {
    "code": "activity load pace hr power drift zones comparison readiness overload recovery safety replay report scan",
    "knowledge": "methods workouts science interventions race nutrition strength road trail",
    "ai": "daily weekly research discovery plan vision chat",
}.items():
    for name in names.split():
        ai = kind == "ai"
        live = name in ("pace", "safety", "scan", "interventions") or ai
        caps = frozenset(["vision" if name == "vision" else "text"]) if ai else frozenset()
        REGISTRY[name] = Skill(name, "1.0", kind,
            "Review" if not ai else "TaskPermission", "Result",
            ("gateway", "policy") if ai else ("policy", "reviewed_kb") if name in ("scan","interventions")
            else ("policy",), caps, ai, (Mode.LOCAL, Mode.CLOUD) if ai else tuple(Mode),
            "revalidate before recommendation", ("T07" if name == "vision" else "T06" if ai else
            {"pace":"T04","interventions":"T05","scan":"T11","safety":"T10"}.get(name,"pending:"+name),),
            live)


for key in ("count", "meters", "elapsed", "elapsed_pace"):
    definition = METRICS[key]
    name = "activity." + key
    REGISTRY[name] = Skill(
        name, definition.version, "code", "Analysis", "AnalyticalResult",
        ("local snapshot", "metric registry"), frozenset(), False, tuple(Mode),
        "read only, no recommendation", (definition.evidence,), True,
        Specification(key, definition.sports, definition.inputs, definition.formula))


@dataclass(frozen=True)
class Review:
    goal: str = ""
    hot_forecast: bool | None = None
    weather_source: str = ""
    valid_until: int = 0
    prerequisites: frozenset[str] = frozenset()
    duration_s: float | None = None
    distance_m: float | None = None
    feedback: str = ""


@dataclass(frozen=True)
class Intervention:
    ref: str
    factor: str
    action: str
    evidence: str
    expires: int
    prerequisites: frozenset[str]
    evidence_review: str
    safety_review: str


@dataclass(frozen=True)
class Result:
    status: str
    reason: str
    value: float | str | None = None
    source: str = ""


class Engine:
    def __init__(self, gateway, read_snapshot, clock):
        self.gateway, self.read_snapshot, self.clock = gateway, read_snapshot, clock
        self.kb = {}
        self.backlog = set()
        self.trace = []
        self.cache = {}
        self.jobs = {}

    def analyze(self, skill_id, request: Analysis, local):
        skill = REGISTRY[skill_id]
        if not skill.analysis or not isinstance(request, Analysis):
            raise ValueError("analysis contract required")
        stamp = self.clock()
        result = local.evaluate(skill, request, stamp)
        self.trace.append((stamp, skill_id, skill.version, result.readiness,
                           result.reasons, result.source, VERSION, ()))
        return result

    def import_reviewed(self, item: Intervention):
        # Trusted curator boundary, not an athlete-facing upload endpoint.
        if not all((item.ref, item.factor, item.evidence, item.evidence_review,
                    item.safety_review, item.expires > self.clock())):
            raise ValueError("review evidence required")
        self.kb[item.ref] = item
        self.cache.clear()

    def run(self, skill_id, data=Review(), *, scheduled=False, confirmed=False, manual=""):
        skill = REGISTRY[skill_id]
        if skill.analysis:
            raise ValueError("use analyze with scoped local data")
        now = self.clock()
        start = len(self.gateway.ledger)
        result = self._execute(skill, data, now, scheduled, confirmed, manual)
        self.trace.append((now, skill_id, skill.version, result.status, result.reason,
                           result.source, VERSION, tuple(r.task_id for r in self.gateway.ledger[start:])))
        return result

    def _execute(self, skill, data, now, scheduled, confirmed, manual):
        if not skill.implemented:
            return Result("partial", "NOT_IMPLEMENTED")
        if skill.skill_id == "pace":
            d, t = data.distance_m, data.duration_s
            if not all(type(x) in (int,float) and isfinite(x) and x > 0 for x in (d,t)):
                return Result("partial", "MISSING_METRICS")
            return Result("ok", "SECONDS_PER_KM", t * 1000 / d, "pace/1.0")
        try:
            snapshot: Snapshot = self.read_snapshot()
            revision = snapshot.revision
        except Exception:
            return Result("blocked", "POLICY_ERROR")
        if skill.requires_ai:
            action, reason = self.gateway.invoke(skill.skill_id, skill.capabilities, now,
                scheduled=scheduled, confirmed=confirmed, manual=manual)
            if action is None:
                return Result("partial", reason)
            if type(action) is not str:
                return Result("blocked", "INVALID_OUTPUT")
            source = "mock"
            value = action
        elif skill.skill_id == "safety":
            action, source, value = "maintain", VERSION, None
        else:
            if data.feedback == "stop":
                return Result("blocked", "FEEDBACK_STOP")
            if not data.goal:
                return Result("partial", "MISSING_GOAL")
            if data.goal == "marathon":
                if (not data.weather_source or type(data.hot_forecast) is not bool
                        or now >= data.valid_until):
                    return Result("partial", "MISSING_WEATHER")
                if not data.hot_forecast:
                    return Result("ok", "NO_TRIGGER")
                factor = "marathon_heat"
            else:
                factor = data.goal
            cache_key = (factor, data.prerequisites)
            match = self.cache.get(cache_key)
            if not match or match.expires <= now:
                matches = [x for x in self.kb.values() if x.factor == factor and x.expires > now]
                if not matches:
                    self.backlog.add(factor)
                    return Result("insufficient_knowledge", "RESEARCH_NEEDED")
                match = next((x for x in matches if x.prerequisites <= data.prerequisites), None)
                if not match:
                    return Result("partial", "PREREQUISITES")
                self.cache[cache_key] = match
            self.backlog.discard(factor)
            action, value, source = match.action, match.ref, match.evidence
        verdict = revalidate(self.read_snapshot, action, revision, VERSION)
        if verdict.status != "Allow":
            return Result("blocked", verdict.reason, source=source)
        return Result("draft" if skill.requires_ai else "ok", verdict.reason, value, source)

    def review(self, data, *, research=False, confirmed=False, scheduled=False):
        """Optional escalation only for an unresolved knowledge gap."""
        metrics = self.run("pace", data) if data.distance_m is not None else None
        local = self.run("scan", data)
        if local.status != "insufficient_knowledge" or not research:
            return metrics, local
        draft = self.run("research", scheduled=scheduled, confirmed=confirmed)
        return metrics, draft if draft.status in ("draft", "blocked") else local

    def schedule(self, job_id, due, skill_id, read_data, interval=0):
        if interval < 0:
            raise ValueError("negative interval")
        self.jobs[job_id] = (due, skill_id, read_data, interval)

    def tick(self):
        now = self.clock()
        results = {}
        for key, (due, skill, read, period) in list(self.jobs.items()):
            if due > now:
                continue
            results[key] = self.run(skill, read(), scheduled=True)
            if period:
                self.schedule(key, due + ((now - due)//period + 1)*period, skill, read, period)
            else:
                del self.jobs[key]
        return results


