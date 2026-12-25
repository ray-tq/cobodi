# 004H · Installability and lifecycle

PO-004H-02 supersedes earlier device testing plans. Phone access, HTTPS and installation are DEFERRED. No installation actions are requested.

The baseline was a Next static export with viewport-fit and safe-area CSS, no app manifest or worker. The bounded build uses the existing sidebar vector mark and the Sharp installation supplied by Next to emit 180, 192 and 512 px PNGs. Only the authenticated demo HTML advertises the manifest and Apple touch icon. COBODI Demo starts at / with scope / on a dedicated origin, standalone preference, aqua theme and light background. No provider secrets or runtime state in assets.

Chromium touch smoke verifies a secure context, link, name, scope, display, icon dimensions, no Cache Storage entries, no worker registrations and empty app local/session storage. It checks no-store on the authenticated projection. The static export can be rebuilt with npm --prefix web run build. No persistent shell cache or worker to version or evict. New hashed Next assets load on fresh navigation. An installed browser may retain old icon or manifest metadata. Upgrade and uninstall behavior on real devices remains unverified.

- [Installability guidance](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable) distinguishes secure-origin and manifest requirements from browser installation policy. A standalone preference cannot prove a successful install.
- [Safari on iPhone](https://support.apple.com/guide/iphone/open-as-web-app-iphea86e5236/27/ios/27) uses Share and Add to Home Screen, with Open as Web App where available. Standalone storage, Android installation versus shortcut, second launch, logout and server restart remain unverified.
- When the loaded preview loses connectivity, the cover hides content and disables interaction. Online, retry, visibility and page restoration trigger health checks. A healthy response after loss reloads the page. A 401 gates the UI until login. There is no offline cold start, write queue or automatic sync. Health polling can lag a silent network failure. Server-side denial is authoritative. Clearing a cookie is the simulated stale-session browser case. Timer expiry and invalidation are tested separately on the backend.

The active fallback is the existing Mac runtime. No Apple or Android installation, native equivalence, real-device update or independent runtime is inferred from these tests.
