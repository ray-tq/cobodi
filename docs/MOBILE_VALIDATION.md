# 004H · browser validation and performance

## Environment and boundaries

Mac ARM64, Chromium 161.0.8219.4, synthetic loopback HTTP, no throttling. Separate temp profile with 13 fixture activities, disabled provider client and stopped worker. No live account or phone evidence. Ordinary local browser tests and the isolated authenticated demo run independently. Reproduce with the locked web build, TypeScript check and python -B -m scripts.smoke. The latter uses ephemeral loopback sockets and no TLS credentials.

|Target|Disposition|
|---|---|
|Chromium responsive|320, 375, 390, 430, 768, 844 landscape, 1024 and 1440 CSS pixels. Navigation, dock, overflow, keyboard, deep link, reload, back and text enlargement checks.|
|Chromium touch emulation|390 × 844. A/B Today, countdown and index, drawer dismissal, five tabs, feed, filters, detail, splits, tap chart, week/month, mosaic, multiple and empty days, long titles and three local PNG aspect ratios. Multi-session and long-title edge cases use synthetic response overrides.|
|Connected lifecycle|Login, logout, missing cookie, protected API denial, offline cover, unavailable health response and recovery. No application storage entries, service worker or persistent API cache in the tested context.|
|iPhone Safari and Home Screen|DEFERRED / NOT TESTED. A desktop Safari certificate warning and local TLS verification cannot establish phone access.|
|Android Chrome and installed PWA|DEFERRED / NOT TESTED. No physical model, OS, installation or screenshots recorded.|

## Representative measurements

One retained synthetic run. Playwright measured wall time from action start to a visible selector and two animation frames. Cold starts use a fresh browser context. Same-context reload is a repeat navigation with no-store. Rendering and automation overhead are included. No thresholds or production claims.

|Action|ms|
|---|---:|
|Cold login page|140|
|Login submit to Today target|1091|
|Repeat Today reload|585|
|Activity feed|291|
|Detail|178|
|Chart touch|82|
|Calendar navigation|510|
|Online event to connected banner|317|

Recovery also required the goal card to return after the timed banner. App restart invalidation and timer expiry have separate backend tests. No Mac power-off, physical safe area, actual file sharing, installed update or live sync claim. Additional mobile fidelity remains deferred.
