"""CB-000-002 v1. UTC timestamps are Unix seconds, scoped to one athlete."""
from dataclasses import dataclass
from typing import Literal, Protocol, Generic, TypeVar
from math import isfinite

Source = Literal["coros", "weather", "course", "feedback", "nutrition", "research", "fit", "csv"]
T = TypeVar("T")


@dataclass(frozen=True)
class Reading(Generic[T]):
    source: Source
    source_id: str
    version: str
    observed_at: int
    available_at: int
    expires_at: int
    value: T | None
    missing_reason: str | None = None

    def at(self, cutoff: int) -> T | None:
        if self.missing_reason or not self.source_id or not self.version:
            return None
        if max(self.observed_at, self.available_at) <= cutoff < self.expires_at:
            return self.value
        return None


class Provider(Protocol[T]):
    def fetch(self, subject: str, start: int, end: int) -> list[Reading[T]]: ...


@dataclass(frozen=True)
class Environment:
    temperature_c: float | None
    humidity_pct: float | None
    station_id: str
    valid_at: int


@dataclass(frozen=True)
class Metric:
    name: str
    unit: str
    baseline: float
    expected: float
    meaningful_delta: float
    actual: float | None


@dataclass(frozen=True)
class Outcome:
    hypothesis: str
    protocol_version: str
    protocol: str
    context: dict[str, str]
    adherence: float | None
    metrics: tuple[Metric, ...]
    confounders: tuple[str, ...]
    review_at: int
    evidence_ids: tuple[str, ...]
    confidence: Literal["low", "medium", "high"]
    result: Literal["improved", "no_meaningful_change", "worse", "inconclusive"]
    decision: Literal["keep", "modify", "stop", "reassess"]
    stop_conditions: tuple[str, ...]

    def __post_init__(self):
        if not all((self.hypothesis, self.protocol_version, self.protocol, self.context,
                    self.metrics, self.stop_conditions, self.review_at > 0)):
            raise ValueError("missing protocol")
        if self.result not in ("improved", "no_meaningful_change", "worse", "inconclusive") or (
            self.confidence not in ("low", "medium", "high") or
            self.decision not in ("keep", "modify", "stop", "reassess")):
            raise ValueError("invalid evaluation")
        if self.adherence is not None and not 0 <= self.adherence <= 1:
            raise ValueError("invalid adherence")
        for m in self.metrics:
            if not m.name or not m.unit or m.meaningful_delta <= 0 or not all(
                isfinite(v) for v in (m.baseline, m.expected, m.meaningful_delta)
            ) or (m.actual is not None and not isfinite(m.actual)):
                raise ValueError("invalid metric")
        if self.result != "inconclusive" and (not self.evidence_ids or not self.adherence
                or any(m.actual is None for m in self.metrics)):
            raise ValueError("insufficient observations")

@dataclass(frozen=True)
class Activity:
    external_id: str
    sport: str
    start_utc: int
    duration_s: float
    distance_m: float | None


@dataclass(frozen=True)
class Course:
    race_id: str
    distance_m: float
    ascent_m: float | None
    surface: str | None


@dataclass(frozen=True)
class Feedback:
    pain: bool | None
    rpe: int | None
    fatigue: int | None


@dataclass(frozen=True)
class Nutrition:
    confirmed: bool
    energy_kcal: float | None
    carbohydrate_g: float | None


@dataclass(frozen=True)
class Publication:
    citation: str
    published_at: int
    population: str
    limitations: str


class Sources(Protocol):
    coros: Provider[Activity]
    weather: Provider[Environment]
    course: Provider[Course]
    feedback: Provider[Feedback]
    nutrition: Provider[Nutrition]
    research: Provider[Publication]
