# 004E · Findings disposition

Severity is an engineering triage estimate for this review. No issue closes on implementation alone. The public baseline contains two older definitions. The other unavailable IDs below have no attributable evidence or root cause here. Preserve each as unassessed, unvalidated and open until the architect supplies the source register. No renumbering or inference of equivalence.

|ID|Severity|Evidence and cause|Implementation and validation|Disposition and reason|
|---|---|---|---|---|
|RV-094|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-095|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-096|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-097|Medium|Repeated MCP discovery dominates setup in the request ledger|Measured live session cost, see SYNC_REVIEW.md|Open for new activity latency and expiry, linked to RV-107|
|RV-098|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-099|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-100|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-101|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-102|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-103|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-104|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-105|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-106|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-107|Medium|Setup repeated between jobs|Single-session reads within a job confirmed in fixtures and observed on Mac|Partial mitigation for RV-097. Cross-job reuse deferred until expiry correctness is tested|
|RV-108|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-109|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-110|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-111|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-112|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-113|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-114|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-115|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-116|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-117|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-118|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-119|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-120|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-121|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-122|Unknown|Original definition unavailable|Unassessed, no validation claimed|Open pending source register|
|RV-123|High|Raw lap distance without units|Explicit conversions and paired road contract. Live and synthetic agreement|Partial. Other unlabeled sports remain hidden|
|RV-124|High|Raw clocks and pace|Shared clock and pace formatter. Road detail checked against local reference|Scoped pass. Other source variants require evidence|
|RV-125|High|Activity and moving labels mixed|Separate observation and context. Fallback and missing cases tested|Partial. Provider Total Time and effort terminology need verification|
|RV-126|High|Duplicate group and numeric modes|Group arithmetic checked. Explicit steps supported, neutral fallback|Partial. Numeric step meanings unconfirmed|
|RV-127|Medium|Flat activity rows|R02 recent cards and paginated feed. Browser navigation, filters and keyboard checked|Scoped pass for tested sports|
|RV-128|Medium|No context hierarchy|Six areas and discrete recovery samples. Local render and keyboard checks|Partial. Limited exercise and structured workout evidence|
|RV-129|Low|Inconsistent reading labels|Metric layer and 16 icon mappings, build and mobile smoke|Pending owner visual review|
|RV-130|Low|No verified route source|Unavailable state checked. No maps or GPS export|Deferred until approved verified coordinates exist|
|RV-131|Medium|Effect labels absent|Source numeric readings verified against private reference|Partial. Provider classes and scale boundaries unverified|
|RV-132|Medium|One layout for all sports|Run, strength, swim and unknown fixtures rendered|Partial. Stroke, sets and cycle cadence need adapters|
|RV-133|High|No independent app-to-source reconciliation|Road sample matched within documented scope. See ANALYTICS.md|Partial. More sports and semantic labels pending|
|RV-134|Medium|Intent absent|Null, explicit other, change and clear tested|Scoped pass for manual edits|
|RV-135|High|Time denominator ambiguous|Single context function shared by cards and detail, cohort tests|Partial. Structured main sets cannot be asserted without evidence|
|RV-136|High|Elapsed substitution risk|Synthetic race, simulation, zero and missing inputs tested|Partial. Official event validation remains separate|
|RV-137|Medium|Edits at risk during sync|Scoped preference history, refresh, new DB connection and browser reload tested|Pending live user edit over subsequent source revision. No real classifications changed|
