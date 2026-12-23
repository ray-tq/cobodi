# Public requirements · 004D-GIT
|Brief|Design|Module|Acceptance|Phase|State|Evidence|
|---|---|---|---|---|---|---|
|L2 · Keep personal data local and disable paid AI by default.|[Design](ARCHITECTURE.md)|foundation|Free default|004D|Implemented|test_modes|
|L3 · Read activities only through approved OAuth and allowlisted tools.|[Design](ARCHITECTURE.md)|coros|deny writes|004D|Implemented|test_coros|
|L4 · Distinguish verified metrics from missing data.|[Design](ARCHITECTURE.md)|quality|applicable denominator|004D|Implemented|test_revision2|
|L5 · Protect local backups with authenticated encryption.|[Design](ARCHITECTURE.md)|protection|rollback|004D|Implemented|test_protection|
|L6 · Gate public changes on offline tests and publication review.|[Design](ARCHITECTURE.md)|public_check|staged scan|004D|Implemented|CI|
|L7 · Defer adaptive coaching and brand rollout to approved milestones.|[Design](ARCHITECTURE.md)|roadmap|no rollout|004D|Deferred|PROJECT_STATUS|
|L9 · - Training cycle|[Design](ARCHITECTURE.md)|export_project|remove values|004D|Implemented|test_export|
|L10 · - Goal|[Design](ARCHITECTURE.md)|export_project|remove values|004D|Implemented|test_export|
|L11 · - Coach-prescribed training plan|[Design](ARCHITECTURE.md)|export_project|remove values|004D|Implemented|test_export|
|L12 · - Critical checkpoint|[Design](ARCHITECTURE.md)|export_project|remove values|004D|Implemented|test_export|
|L13 · - Peak Long Run|[Design](ARCHITECTURE.md)|export_project|remove values|004D|Implemented|test_export|
|L14 · - Actual race result|[Design](ARCHITECTURE.md)|export_project|remove values|004D|Implemented|test_export|

Addendum 01 · [setup](MACOS.md) → platform_store, dev.py and scripts.portable → test_portability, platform_smoke and CI. Hardware validation pending.
