"""Pure contracts. Evidence ceilings follow docs/READINESS.md in row order."""
from dataclasses import dataclass
from datetime import date
from typing import Literal

LIMITED = "READY WITH LIMITATIONS"
PENDING = "PENDING VALIDATION"
SHORT = "INSUFFICIENT DATA"
ABSENT = "NOT IMPLEMENTED"


@dataclass(frozen=True)
class Requirement:
    ceiling: str
    evidence: str
    minimum: int = 1


CAPABILITIES = {
    "Basic activity analytics": Requirement(LIMITED, "one verified current observation"),
    "Historical trends": Requirement(SHORT, "complete equal periods", 2),
    "Running assessment": Requirement(SHORT, "comparable effort windows", 2),
    "Individual intensity profile": Requirement(ABSENT, "dated threshold and calibrated model"),
    "Training load": Requirement(PENDING, "independently matched provider periods"),
    "Recovery": Requirement(SHORT, "aligned recovery series"),
    "Race performance": Requirement(PENDING, "confirmed independent finish"),
    "Long-run progression": Requirement(SHORT, "confirmed comparable long runs", 2),
    "HR drift and aerobic decoupling": Requirement(ABSENT, "aligned steady HR and output series", 2),
    "Running power": Requirement(SHORT, "device matched watt samples", 2),
    "Trail intelligence": Requirement(SHORT, "comparable terrain profiles", 2),
    "Swimming intelligence": Requirement(PENDING, "reconciled lengths and rests"),
    "Strength and Core": Requirement(ABSENT, "exercise-level sets, repetitions and load"),
    "Goal feasibility and adaptation": Requirement(ABSENT, "validated baseline, feedback and safety model"),
}


def gate(capability, valid, flags=()):
    req = CAPABILITIES[capability]
    if "not_applicable" in flags or "adapter_unsupported" in flags:
        return "UNSUPPORTED"
    if valid < req.minimum:
        if set(flags) - {"missing", "not_enriched", "partial", "insufficient_samples", "not_synchronized"}:
            return "BLOCKED BY QUALITY"
        if req.ceiling != ABSENT:
            return SHORT
    return req.ceiling


@dataclass(frozen=True)
class Analysis:
    sport: str
    first: date
    last: date
    max_age_ms: int | None = None
    activity_id: str | None = None
    period: str = "range"

    @classmethod
    def calendar(cls, sport, anchor, period, **options):
        from calendar import monthrange
        from datetime import timedelta
        first = last = anchor
        if period == "week":
            first -= timedelta(days=anchor.weekday())
            last = first + timedelta(days=6)
        elif period == "month":
            first = anchor.replace(day=1)
            last = anchor.replace(day=monthrange(anchor.year, anchor.month)[1])
        elif period != "day":
            raise ValueError("calendar period")
        return cls(sport, first, last, period=period, **options)


@dataclass(frozen=True)
class Specification:
    metric: str
    sports: frozenset[str]
    required: tuple[str, ...]
    method: str
    capability: str = "Basic activity analytics"
    optional: tuple[str, ...] = ()
    granularity: str = "current activity summary"
    history: str = "observed only"
    quality: str = "verified scoped records only"
    cost: str = "linear local scan"

    @property
    def requirement(self):
        return CAPABILITIES[self.capability]


@dataclass(frozen=True)
class Coverage:
    requested: tuple[date, date]
    zone: str
    scanned: tuple[tuple[str, str], ...]
    gaps: tuple[tuple[str, str], ...]
    truncated: tuple[tuple[str, str], ...]
    activities: int
    applicable: int
    valid: int
    missing: int
    oldest_persisted_ms: int | None
    enrichment_complete: int
    parsing: str = "upstream completeness unknown"
    endpoint: str = "list only"
    period: str = "range"
    excluded: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class AnalyticalResult:
    result_id: str
    skill_id: str
    version: str
    subject: str
    metric: str
    value: float | int | None
    unit: str
    calculated_ms: int
    references: tuple[tuple[str, int], ...]
    source: str
    formula_version: str
    coverage: Coverage
    flags: tuple[str, ...]
    readiness: str
    validation: str
    limitations: tuple[str, ...]
    reasons: tuple[str, ...]
    explanation: str
    definition: str
    formula: str
    origin: Literal["measured", "provider-derived", "COBODI-derived", "user-defined", "synthetic"]
    sport: str
