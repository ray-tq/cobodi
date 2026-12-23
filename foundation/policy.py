"""No model calls or model-supplied authorizations."""
from dataclasses import dataclass
from typing import Literal, Callable

VERSION = "safety/0.1"


@dataclass(frozen=True)
class Verdict:
    status: Literal["Allow", "Needs Assessment", "Block"]
    reason: str
    version: str = VERSION


@dataclass(frozen=True)
class Snapshot:
    revision: int
    pain: bool | None
    danger: bool | None
    fresh: bool
    reviewed: bool


def evaluate(s: Snapshot, action: str) -> Verdict:
    if action not in ("maintain", "increase", "heat", "altitude", "intensity",
                      "plyometrics", "downhill", "return", "nutrition"):
        return Verdict("Block", "UNKNOWN_ACTION")
    if s.danger is True or s.pain is True:
        return Verdict("Block", "DANGER" if s.danger is True else "PAIN")
    if s.danger is not False or s.pain is not False or s.fresh is not True:
        return Verdict("Needs Assessment", "MISSING_OR_STALE")
    if action != "maintain" and s.reviewed is not True:
        return Verdict("Needs Assessment", "REVIEW_REQUIRED")
    return Verdict("Allow", "CHECKS_PASSED")


def revalidate(read: Callable[[], Snapshot], action: str, revision: int, version: str) -> Verdict:
    try:
        current = read()
        result = evaluate(current, action)
        if result.status == "Block":
            return result
        if version != VERSION or current.revision != revision:
            return Verdict("Block", "STALE_APPROVAL")
        return result
    except Exception:
        return Verdict("Block", "POLICY_ERROR")


@dataclass(frozen=True)
class ResearchCase:
    case_id: str
    context: str
    anomaly: bool
    event: bool
    due: bool
    expected: str  # evaluator only, never passed to routing


def route(*, anomaly: bool, event: bool, due: bool, remaining: int,
          duplicate: bool) -> tuple[str, ...]:
    if remaining <= 0 or duplicate:
        return ()
    modes = []
    if anomaly:
        modes.append("problem")
    if due or event:
        modes.append("opportunity")
    return tuple(modes[:remaining])
