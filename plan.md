# BugScout — Development Plan

Status: Phase 1 (Core POC) — In Progress

1) Objectives
- Deliver an MVP that scans a URL, explores pages with Playwright + browser-use, detects issues (HTTP/console/resource/a11y/perf/layout), and streams live progress via SSE.
- Provide a React + TypeScript + Tailwind UI with Watch Mode toggle, live log, issues table + drawer, timeline thumbnails, and report download.
- Enforce guardrails: SSRF/IP block, same-origin toggle, robots.txt respect, crawl limits (depth/pages/runtime), safe actions.
- Store all artifacts (JSON + screenshots) under /storage/{scan_id} and persist Scan/PageVisit/Issue to MongoDB with indexes.

2) Implementation Steps (by Phase)

Phase 1 — Core POC (Required for this app)
Goal: Prove the hardest part (autonomous browsing + evidence + SSE) in isolation.
- Backend (FastAPI, /app/backend):
  - Minimal models (in-memory or Mongo) for Scan + PageVisit + Issue (UUIDs; tz-aware datetimes).
  - Endpoint: POST /api/scans (url, watch_mode, limits) → enqueue + start background task.
  - Endpoint: GET /api/scans/:id/stream (SSE): emit progress/page/issue/finished/error.
  - Runner: Launch Playwright Chromium (headless=!watch_mode). Open URL, wait for load, attach listeners (console, pageerror, requests). Take full-page screenshot. Create minimal issues:
    - resource: any failed request to static assets
    - console: any console error
    - http: non-2xx main navigation
  - Save screenshot to /storage/{scan_id}/pages/home.png and write report.json.
  - SSRF/IP block: validate URL (http/https only), block reserved/private ranges.
- Frontend (React + TS + Tailwind, /app/frontend):
  - Home: URL form with Watch Mode toggle → POST /api/scans → redirect to /scan/:id.
  - Scan Details: basic SSE log panel appending events.
- Testsite (backend): /api/testsite endpoints: /broken-image, /broken-link, /console-error, /a11y-violations (static HTML).
- Websearch (prep): research best practice for Playwright + browser-use orchestration and SSE flushing patterns.
- Exit criteria: Submit testsite URL; observe headed run with Watch Mode; receive SSE events; at least one resource/http/console issue + a screenshot saved; report.json generated.
- User Stories (Phase 1):
  1. As a user, I can start a scan with a URL and Watch Mode to observe the live browser.
  2. As a user, I see a live stream of events (progress/page/issue) without refreshing.
  3. As a user, I can run against the built-in testsite and get issues.
  4. As a user, I get a screenshot artifact per visited page.
  5. As a user, I can cancel a scan in-progress (stub if needed in POC).

Phase 2 — V1 App Development (MVP UI + API)
- Backend:
  - Finalize Pydantic models: Scan, PageVisit, Issue; Mongo repositories (motor) with indexes: Scan.created_at(desc), Issue.scan_id, PageVisit.scan_id.
  - Full API surface:
    - POST /api/scans (create + start)
    - GET /api/scans/:id (summary)
    - GET /api/scans/:id/stream (SSE)
    - GET /api/scans/:id/issues (filters: category, severity, q, page, limit)
    - GET /api/scans/:id/pages (page, limit)
    - GET /api/scans/:id/report.json
    - GET /api/scans/:id/report.zip
    - POST /api/scans/:id/cancel
    - GET /api/healthz and /api/testsite/*
  - Runner (BFS exploration): same-origin-only default; robots.txt respect; URL normalization + dedupe; limits (depth/pages/runtime). Device profiles (desktop/mobile). Safe action policy.
  - Evidence paths: /storage/{scan_id}/pages/{slug}.png and /storage/{scan_id}/issues/{issue_id}.png. Build report.json + report.zip (screenshots included).
- Frontend:
  - Home “/”: UrlForm with advanced options (depth, pages, device, sameOriginOnly, respectRobots, maxRuntimeSec, watchMode, auth accordion). Persist last options (localStorage). Recent scans list.
  - Scan “/scan/:id”: ScanStatus with SSE log; Filters; IssuesTable (sortable/paginated) → IssueDrawer (pan/zoom); PageTimeline thumbnails; ReportBar (Download JSON/ZIP, Cancel if running). Use shadcn/ui and data-testid.
  - Apply design tokens (cyan/teal primary), fonts, and states (loading/empty/error).
- Testing (end of Phase 2):
  - Call testing agent for e2e: create scan on /api/testsite; verify live events; verify endpoints; download report zip; cancel scan.
- User Stories (Phase 2):
  1. As a user, I can configure crawl limits and device before starting a scan.
  2. As a user, I can filter issues by category/severity and search by keyword.
  3. As a user, I can open an issue to view a large screenshot and repro steps.
  4. As a user, I can browse a timeline of page thumbnails captured during the scan.
  5. As a user, I can download a JSON or ZIP report for sharing.

Phase 3 — Feature Expansion (Heuristics + Accessibility + Perf)
- Add axe-core to generate accessibility issues (WCAG2A/AA; cap per page; severity mapping).
- Layout heuristics: offscreen/overlapped primary CTA; overflow >20%.
- Performance heuristics: TTFB >2000ms or load >8000ms → performance issues; persist timings.
- Console/JS grouping; network table with failed static assets.
- Auth flow (optional): scripted login with selectors; save “auth_ok” screenshot.
- UI polish: charts (severity distribution), improved empty states, toasts; keyboard a11y.
- Testing (end of Phase 3): call testing agent; add unit tests for URL normalization, SSRF/IP block, axe severity mapping; smoke on testsite for 404 img, 404 link, console error, a11y.
- User Stories (Phase 3):
  1. As a user, I receive accessibility findings with rule IDs and severity.
  2. As a user, I see performance flags when a page is slow.
  3. As a user, I can provide login details so the agent explores behind auth.
  4. As a user, I can see grouped console errors with excerpts.
  5. As a user, I can view network failures per page with status and URLs.

Phase 4 — Hardening & Ops Polish
- Concurrency controls, graceful cancel; robust SSE flushing; backpressure-safe queues.
- Structured logging (structlog), error handling, retries (tenacity) for transient browser failures.
- Security: destructive-action denylist; strict URL validation; robots.txt overrides behind a toggle; rate limiting.
- Health checks, metrics counters, and basic resource usage logging; Watch Mode safety notice.
- Final QA pass; documentation (README + usage); improve test coverage and CI-friendly smoke.
- Testing (end of Phase 4): call testing agent for comprehensive suite; fix regressions.
- User Stories (Phase 4):
  1. As a user, canceling immediately stops the agent and marks scan as canceled.
  2. As a user, the stream clearly shows progress and completion without hanging.
  3. As a user, invalid or private-network URLs are rejected with helpful errors.
  4. As a user, long scans respect the runtime/page/depth limits.
  5. As a user, the app remains stable across multiple concurrent scans.

Architecture & Constraints
- Keep current repo layout: /app/backend (API) and /app/frontend (Web); map to conceptual /api and /web; use /storage for artifacts.
- Backend binds 0.0.0.0:8001; prefix all routes with /api; use env MONGO_URL; use UUIDs + timezone.utc.
- Frontend reads REACT_APP_BACKEND_URL; reuse shadcn/ui components; data-testid on all interactive/info elements.

3) Next Actions (Immediate)
- Create /storage scaffolding; wire minimal Scan model and SSE endpoints.
- Install and validate Playwright in backend; implement runner for single-page visit with Watch Mode.
- Build Home form (URL + Watch Mode) and Scan page with live SSE log.
- Add /api/testsite pages; run the POC against /api/testsite and verify artifacts/issues.
- Call testing agent for POC e2e; fix until green.

4) Success Criteria (Accept/Done)
- Submitting a valid URL creates a Scan and starts SSE: queued → running → done/canceled/error with live logs.
- On /api/testsite, Issues include resource(404 img), http(404 link), console(error), and accessibility violations (by Phase 3); each with screenshots/URLs/selectors when applicable.
- Watch Mode opens a headed browser when enabled and headless when off.
- report.zip contains report.json plus referenced screenshots; endpoints for issues/pages support filters and pagination.
- same_origin_only ON prevents external link following; OFF allows it within limits.
- Canceling a scan halts exploration and marks status=canceled.
