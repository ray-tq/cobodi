"""Shared taxonomy and analytical semantics. No provider I/O."""
from dataclasses import dataclass

TITLES=dict(road="Chạy",trail="Trail",swim="Bơi",strength="Sức mạnh",
            core="Core",cycling="Đạp xe",walking="Đi bộ",hiking="Hiking",
            trekking="Trekking",cardio="Workout",yoga="Yoga",other="Khác")
RUN={"road","trail"}
LAND=RUN|{"walking","hiking","trekking","cycling"}
APPLIES={"effort":RUN,"adjusted":RUN,"moving_pace":RUN,"calories":None,"load":None,"aerobic":None,"anaerobic":None,"seconds":None,"hr":None,"meters":LAND|{"swim"},"pace":RUN,"power":RUN|{"cycling"},
         "gain":LAND,"cadence":RUN,"speed":{"cycling"},"moving":LAND,"elapsed":None,
         "swolf":{"swim"},"sets":{"core","strength"},"lap_duration":LAND|{"swim"}}


METRIC_VERSION = "1.0"


@dataclass(frozen=True)
class Metric:
    id: str
    name: str
    scope: str
    unit: str
    sports: frozenset[str]
    category: str
    aggregation: str = "none"
    inputs: tuple[str, ...] = ()
    formula: str | None = None
    source: str | None = None
    scales: tuple[tuple[str, float], ...] = ()
    validation: str = "unsupported for analysis"
    limitation: str = "Definition only. Requires independent source validation."
    workouts: str = "any"
    constraint: str = "no calculation"
    missing: str = "null with reason"
    version: str = METRIC_VERSION
    evidence: str = "docs/INTELLIGENCE.md"

    @property
    def description(self):
        return f"{self.scope} · {self.name} ({self.unit})"

    @property
    def presentation(self):
        return "{value} " + self.unit


def _inventory():
    yield Metric("elapsed_pace", "Elapsed pace", "activity summary", "s/km",
                 frozenset({"road"}), "observations", "ratio",
                 ("distance_m", "start_s", "end_s"), "1000 * sum(end - start) / sum(distance_m)",
                 "COROS/querySportRecords/records-v1", validation="bounded arithmetic",
                 constraint="same current records with verified positive distance and elapsed seconds",
                 limitation="Watch interval includes stops. Distinct IDs may describe one event.",
                 evidence="tests/test_running.py")
    # Scope, applicable sport override, then ID, unit and exact semantic label.
    groups = {
        ("activity summary", "*"): """
seconds s Activity time
moving s Moving time
pace s/km Average activity pace
moving_pace s/km Moving average pace
effort s/km Effort pace
adjusted s/km Provider adjusted pace
speed m/s Average speed
hr bpm Average heart rate
max_hr bpm Maximum heart rate
power W Average power
cadence spm Average step cadence
gain m Elevation gain
loss m Elevation loss
calories kcal Energy expenditure
load provider-points Provider training load
aerobic provider-score Aerobic training effect
anaerobic provider-score Anaerobic training effect""",
        ("lap", "distance"): """
lap_distance m Individual split distance
lap_duration s Individual split time
lap_hr bpm Individual split mean heart rate""",
        ("lap", "run"): "lap_pace s/km Running split pace",
        ("lap", "swim"): "swolf score Swim length SWOLF",
        ("lap", "strength core"): "sets sets Exercise sets",
        ("time series", "*"): "instant_hr bpm Instantaneous heart rate",
        ("daily health", "*"): """
resting_hr bpm Resting heart rate
hrv ms Heart rate variability protocol unspecified
sleep s Sleep duration
recovery % Provider recovery estimate""",
        ("athlete profile", "*"): """
vo2max ml/kg/min Estimated maximal oxygen uptake
threshold_hr bpm Sport threshold heart rate
pr s Personal record by distance""",
        ("athlete profile", "run"): """
level provider-score Running level
threshold_pace s/km Threshold running pace""",
        ("training period", "*"): "derived_load undefined Independent load model",
        ("activity summary", "run"): "race_result s Confirmed event finish time",
        ("provider prediction", "run"): "prediction s Current equivalent performance",
        ("training period", "run"): "forecast s Future race-day forecast",
        ("user target", "run"): """
target_distance m Goal distance
target_time s Goal finish time
target_pace s/km Goal pace
target_date YYYY-MM-DD Goal date"""
    }
    for (scope, kind), lines in groups.items():
        for line in lines.strip().splitlines():
            key, unit, name = line.split(" ", 2)
            sports = {"run": RUN, "distance": APPLIES["meters"],
                      "*": APPLIES.get("gain" if key == "loss" else key) or TITLES}.get(kind, kind.split())
            yield Metric(key, name, scope, unit, frozenset(sports), scope)
    for key, unit, name, formula in (
        ("gap", "s", "Prediction minus goal", "prediction - target_time"),
        ("tpi", "%", "Relative speed index", "100 * target_time / prediction"),
    ):
        yield Metric(key, name, "training period", unit, frozenset(RUN), "goal comparison",
                     inputs=("target_time", "prediction", "target_distance"), formula=formula,
                     validation="synthetic UI only", evidence="web/contract-smoke.mjs",
                     constraint="positive times, comparable distance, date and basis",
                     limitation="No probability or forecast interpretation")
    for key, unit, name, inputs, scales, formula in (
        ("count", "activities", "Observed activities", ("id",), (), "count distinct current IDs (not confirmed events)"),
        ("meters", "m", "Distance", ("distance_m",), (("km", 1000), ("m", 1)), "sum normalized metres"),
        ("elapsed", "s", "Watch interval", ("start_s", "end_s"), (("s", 1),), "sum(end - start)"),
    ):
        sports = (APPLIES.get(key) or TITLES.keys()) & {"road","trail","swim","strength"}
        yield Metric(key, name, "activity summary", unit, frozenset(sports), "observations",
                     "count" if key == "count" else "sum", inputs, formula,
                     "COROS/querySportRecords/records-v1", scales, "bounded arithmetic",
                     "Current local observations only", constraint="finite nonnegative, ordered timestamps",
                     evidence="tests/test_intelligence.py")


METRICS = {m.id: m for m in _inventory()}
