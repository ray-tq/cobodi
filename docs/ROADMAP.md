# Approved sequence · 004G Technical Closure Review

- 004F-A Data Completion and 004F-B Mobile-first UX share a local Personal Alpha.
- 004G technical preparation is under review. Provider selection and deployment are deferred.
- Proposed next checkpoint after separate approval: 004H local mobile validation planning.
- Phase 2 Sports Intelligence requires capability-specific readiness and Architect approval.
- Phase 3 Knowledge & Proactive Coaching
- Phase 4 Goal-based Adaptive Training
- Phase 5 Nutrition, Body & Race
- Phase 6 AI, Native App & Cross-device
- Phase 7 Validation & Product Maturity

## Historical 004F R03 · [review boundary](004F_R03.md)

Final Architect Review and Demo Acceptance precedes any merge. Track actual historical retrieval separately. No 004G, 004H or Phase 2 start.

## Historical 004G · initial preparation authorization

004F closed conditionally. Security and feasibility → authorization gate → separately authorized private deployment only. 004H and Phase 2 remain gated.

## Current path · Local-first

Architect review of 004G → explicit PO decision on technical closure and PR #5 → separate approval for 004H local mobile validation. Hosting is off this path. Oracle and Google Cloud remain unselected candidates. Reopen hosting only on a new PO request. The Mac remains the only sync owner. All [intelligence gates](READINESS.md) stand.

### 004H feasibility · Architect Recommendation only

- Start with disposable synthetic profiles on Mac loopback. Use responsive browser checks for layout and keyboard behavior. They cannot establish physical touch targets, device safe areas or standalone behavior.
- For Android, evaluate [Chrome USB port forwarding](https://developer.chrome.com/docs/devtools/remote-debugging/local-server) to the disposable loopback server only. Verify localhost, port, Host, Origin and CSRF on the actual device. Remove forwarding and debugging trust after testing.
- For iOS, [Safari Web Inspector](https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios) supports inspection of connected devices. It does not supply a route to the Mac. Before phone testing review a device-restricted HTTPS proxy with trusted certificate, authenticated access, exact host and origin and an isolated fixture backend. The current private preview expects a specific overlay identity and is read-only. Compatibility with a new proxy is unverified.
- A phone's localhost refers to that phone. Never bind the development service to all interfaces, forward the athlete profile, disable TLS or weaken host checks. Confirm [secure context](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts) on the device before PWA checks. Stop if identity, isolation or secure transport fails. Later evidence should separate browser, simulator, physical device and installability results. No 004H work has started.
