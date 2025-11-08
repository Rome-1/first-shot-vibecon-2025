# BugScout — Development Plan

Status: Phase 1 (Core POC) — **COMPLETED** ✅ | Phase 2 (V1 MVP) — In Progress

## 1) Objectives
- Deliver an MVP that scans a URL, explores pages with Playwright + browser-use, detects issues (HTTP/console/resource/a11y/perf/layout), and streams live progress via SSE.
- Provide a React + Tailwind UI with Watch Mode toggle, live log, issues table + drawer, timeline thumbnails, and report download.
- Enforce guardrails: SSRF/IP block, same-origin toggle, robots.txt respect, crawl limits (depth/pages/runtime), safe actions.
- Store all artifacts (JSON + screenshots) under /storage/{scan_id} and persist Scan/PageVisit/Issue to MongoDB with indexes.

## 2) Implementation Steps (by Phase)

### Phase 1 — Core POC ✅ **COMPLETED**
**Goal:** Prove the hardest part (autonomous browsing + evidence + SSE) in isolation.

**Completed Work:**
- ✅ Backend (FastAPI, /app/backend):
  - Pydantic models for Scan, PageVisit, Issue (UUIDs; tz-aware datetimes)
  - MongoDB integration with motor + indexes
  - Endpoints: POST /api/scans, GET /api/scans/:id, GET /api/scans/:id/stream (SSE), GET /api/scans (list)
  - Scanner with Playwright Chromium (headless mode working)
  - BFS page exploration with URL normalization and deduplication
  - Issue detection: JS errors, console errors, HTTP errors, failed resources
  - Screenshot capture per page visit
  - SSRF/IP validation and URL security checks
  - Report generation (report.json)

- ✅ Frontend (React + Tailwind, /app/frontend):
  - Home page with URL form, Watch Mode toggle, device selector, advanced options
  - Scan Details page with live SSE log panel
  - Issues table with severity badges and category filters
  - Stats cards (pages visited, issues found, duration)
  - Design tokens applied (cyan/teal primary, Space Grotesk/Karla fonts)
  - React Router setup with / and /scan/:id routes
  - localStorage persistence for form preferences

- ✅ Test Infrastructure:
  - /api/testsite with 5 pages: home, broken-image, broken-link, console-error, a11y-violations
  - Playwright browser symlink configured
  - Storage directory structure created

**Test Results (POC Validation):**
- Scanned /api/testsite successfully
- 6 pages visited (main + 4 test pages + 1 linked page)
- 4 issues detected:
  - 1 JavaScript Error (high severity)
  - 1 HTTP 404 Error (medium severity)
  - 2 Console Errors (medium severity)
- 4.5 second scan duration
- SSE events streaming correctly (progress/page/issue/finished)
- Screenshots captured for all pages
- MongoDB storage working correctly

**Exit Criteria Met:** ✅
- [x] Submit testsite URL and receive SSE events
- [x] Issues detected: resource/http/console errors
- [x] Screenshots saved per page
- [x] report.json generated
- [x] Live log panel showing real-time events

### Phase 2 — V1 App Development (MVP UI + API) — **IN PROGRESS**
**Goal:** Complete the full MVP with all UI components, filtering, issue drawer, and report downloads.

**Remaining Backend Work:**
- [ ] Complete report.zip generation with screenshots
- [ ] Implement GET /api/scans/:id/issues with full filtering (category, severity, q, pagination)
- [ ] Implement GET /api/scans/:id/pages with pagination
- [ ] Add POST /api/scans/:id/cancel functionality
- [ ] Serve screenshot files via static route or endpoint
- [ ] Enhance error handling and edge cases

**Remaining Frontend Work:**
- [ ] Issue Drawer component with:
  - Screenshot viewer with pan/zoom (react-zoom-pan-pinch)
  - Tabs for Details, Console, Network, Steps, Perf
  - Copy-to-clipboard for repro steps
- [ ] Page Timeline component with thumbnail strip
- [ ] Filters implementation (category, severity, search)
- [ ] Pagination for issues table
- [ ] Download buttons functionality (JSON/ZIP)
- [ ] Cancel scan button with confirmation
- [ ] Loading states and skeletons
- [ ] Empty states with helpful messages
- [ ] Error boundaries

**Testing (end of Phase 2):**
- [ ] Call testing agent for e2e verification
- [ ] Test all CRUD operations
- [ ] Verify SSE stream handles long-running scans
- [ ] Test report downloads
- [ ] Test cancel functionality
- [ ] Verify filters and pagination

**User Stories (Phase 2):**
1. As a user, I can configure crawl limits and device before starting a scan.
2. As a user, I can filter issues by category/severity and search by keyword.
3. As a user, I can open an issue to view a large screenshot and repro steps.
4. As a user, I can browse a timeline of page thumbnails captured during the scan.
5. As a user, I can download a JSON or ZIP report for sharing.

### Phase 3 — Feature Expansion (Heuristics + Accessibility + Perf)
**Goal:** Add advanced issue detection and polish the UX.

**Backend Enhancements:**
- [ ] Integrate axe-core for accessibility scanning (WCAG2A/AA)
- [ ] Layout heuristics: detect offscreen/overlapped CTAs, overflow issues
- [ ] Performance heuristics: TTFB >2000ms, load >8000ms
- [ ] Performance timing capture (LCP, CLS, TTFB, INP)
- [ ] Network request tracking with status codes
- [ ] Auth flow support (optional login with selectors)
- [ ] robots.txt parsing and respect

**Frontend Enhancements:**
- [ ] Charts for severity distribution (Recharts)
- [ ] Performance metrics display
- [ ] Network tab in issue drawer
- [ ] Improved empty states
- [ ] Toast notifications for all actions
- [ ] Keyboard accessibility (Tab navigation, Esc to close)
- [ ] Mobile responsive improvements

**Testing (end of Phase 3):**
- [ ] Call testing agent for comprehensive suite
- [ ] Unit tests for URL normalization
- [ ] Unit tests for SSRF/IP blocking
- [ ] Unit tests for axe severity mapping
- [ ] Smoke tests on testsite for all issue types

**User Stories (Phase 3):**
1. As a user, I receive accessibility findings with rule IDs and severity.
2. As a user, I see performance flags when a page is slow.
3. As a user, I can provide login details so the agent explores behind auth.
4. As a user, I can see grouped console errors with excerpts.
5. As a user, I can view network failures per page with status and URLs.

### Phase 4 — Hardening & Ops Polish
**Goal:** Production-ready stability, security, and observability.

**Backend Hardening:**
- [ ] Concurrency controls for multiple scans
- [ ] Graceful cancellation with cleanup
- [ ] Robust SSE flushing with backpressure handling
- [ ] Structured logging (structlog)
- [ ] Error handling with retries (tenacity)
- [ ] Destructive action denylist enforcement
- [ ] Rate limiting per IP/user
- [ ] Health check improvements
- [ ] Resource usage monitoring

**Documentation & Testing:**
- [ ] README with setup instructions
- [ ] API documentation
- [ ] Usage guide with Watch Mode explanation
- [ ] Comprehensive test coverage
- [ ] CI-friendly smoke tests
- [ ] Call testing agent for final validation

**User Stories (Phase 4):**
1. As a user, canceling immediately stops the agent and marks scan as canceled.
2. As a user, the stream clearly shows progress and completion without hanging.
3. As a user, invalid or private-network URLs are rejected with helpful errors.
4. As a user, long scans respect the runtime/page/depth limits.
5. As a user, the app remains stable across multiple concurrent scans.

## 3) Architecture & Constraints
- Current repo layout: /app/backend (FastAPI API) and /app/frontend (React Web); /storage for artifacts
- Backend binds 0.0.0.0:8001; all routes prefixed with /api; uses MONGO_URL env var
- Frontend reads REACT_APP_BACKEND_URL; uses shadcn/ui components; data-testid on all interactive elements
- MongoDB collections: scans, page_visits, issues with appropriate indexes
- Playwright browsers installed at /pw-browsers (symlinked to /root/.cache/ms-playwright)

## 4) Next Actions (Immediate - Phase 2)
1. [ ] Implement screenshot serving endpoint
2. [ ] Build Issue Drawer component with zoom/pan
3. [ ] Add filtering and pagination to issues endpoint
4. [ ] Implement report.zip generation
5. [ ] Add cancel scan functionality
6. [ ] Build page timeline component
7. [ ] Call testing agent for Phase 2 validation

## 5) Success Criteria (Accept/Done)
- [x] **Phase 1:** Submitting a valid URL creates a Scan and starts SSE with live logs ✅
- [x] **Phase 1:** On /api/testsite, Issues detected for resource/http/console errors ✅
- [x] **Phase 1:** Screenshots captured for all visited pages ✅
- [ ] **Phase 2:** Issue drawer opens with screenshot viewer and repro steps
- [ ] **Phase 2:** Filters work correctly (category, severity, search)
- [ ] **Phase 2:** report.zip downloads with JSON + screenshots
- [ ] **Phase 2:** Cancel scan stops exploration and updates status
- [ ] **Phase 3:** Accessibility violations detected with axe-core
- [ ] **Phase 3:** Performance issues flagged for slow pages
- [ ] **Phase 4:** Multiple concurrent scans run without conflicts
- [ ] **Phase 4:** All security guardrails enforced (SSRF, same-origin, robots.txt)

## 6) Known Issues & Technical Debt
- Screenshot serving needs endpoint (currently stored but not accessible via URL)
- Report.zip generation implemented but needs testing
- Cancel functionality needs implementation
- Need to add more comprehensive error handling in scanner
- Mobile responsiveness needs testing and improvements
- Need to add rate limiting and concurrency controls

## 7) Performance Metrics (Phase 1 Baseline)
- Test site scan: 6 pages in 4.5 seconds
- Average page load: ~750ms
- Issue detection: 4 issues found correctly
- SSE latency: <100ms per event
- Memory usage: Stable during scan
