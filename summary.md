<analysis>
The user reported critical bugs in the BugScout application - an AI-powered website scanner that uses Playwright for autonomous browser automation. The main issues were: (1) Watch mode failing with "Missing X server or $DISPLAY" errors when attempting to launch headed browsers in a container environment, (2) Screenshots being captured but not accessible in the UI due to missing serving endpoint, (3) "Error: undefined" appearing in logs from improper error handling, (4) Frontend filters present but not connected to backend API, and (5) Cancel button UI present but functionality needed verification.

The approach taken involved: Installing Xvfb virtual display server for headed browser support, implementing screenshot serving endpoint with security validation, enhancing error handling throughout the stack, connecting frontend filters to backend API with proper state management, and verifying all functionality through direct API testing and UI validation.

Key achievements: Watch mode now successfully launches headed browsers using Xvfb with proper environment variable management and cleanup, screenshot endpoint serves images correctly with directory traversal protection, error handling improved with traceback logging and null safety checks, filters trigger backend API calls and refetch data on changes, and all functionality verified working through multiple test scans.
</analysis>

<product_requirements>
**Primary Problem:**
Fix critical bugs preventing BugScout from functioning correctly in production container environment, specifically:
- Watch mode crashes with X server errors
- Screenshots inaccessible in UI despite being captured
- Undefined errors appearing in logs
- Filters not functional despite UI being present

**Specific Features Requested:**
1. Watch Mode functionality - Enable headed browser viewing in container environment
2. Screenshot serving - Make captured screenshots accessible via API endpoint
3. Error handling - Eliminate undefined errors and improve error reporting
4. Filter functionality - Connect category/severity/search filters to backend
5. Cancel button - Verify functionality (already implemented in Phase 1)

**Acceptance Criteria:**
- Scans complete successfully with watch_mode=true without X server errors
- Screenshots display correctly in issue drawer
- No undefined errors in frontend console or backend logs
- Category and severity filters trigger backend API calls
- Search query filters issues correctly
- Cancel button stops scan and cleans up resources

**Constraints:**
- Running in Kubernetes container without native X display
- Cannot modify core environment variables permanently
- Must maintain compatibility with existing headless mode
- Must preserve all Phase 1 functionality
- Frontend must use existing Shadcn/UI components

**Technical Requirements:**
- Backend: Python 3.11, FastAPI, Playwright 1.55.0
- Frontend: React 19, TypeScript, Tailwind CSS
- Container: Debian-based with Xvfb support
- Browser: Chromium (full version, not headless-shell)
- Storage: Local filesystem at /app/storage/
</product_requirements>

<key_technical_concepts>
**Languages and Runtimes:**
- Python 3.11 (backend)
- JavaScript/React 19 (frontend)
- Node.js with Yarn package manager

**Frameworks and Libraries:**
- FastAPI 0.110.1 - async web framework
- Playwright 1.55.0 - browser automation
- Motor 3.3.1 - async MongoDB driver
- Xvfb - X virtual framebuffer for headless display
- React Router DOM 7.5.1 - routing
- Shadcn/UI - component library

**Design Patterns:**
- Repository pattern for database access
- Background task execution for long-running scans
- Event streaming with Server-Sent Events (SSE)
- Resource cleanup with context managers
- Observer pattern for page event listeners
- Singleton pattern for database connection

**Architectural Components:**
- RESTful API with FastAPI
- MongoDB document database
- Async/await throughout for non-blocking I/O
- Server-Sent Events for push notifications
- Browser automation with Playwright
- Virtual display server (Xvfb)
- File storage for screenshots

**External Services:**
- MongoDB (local instance)
- Playwright browser binaries (Chromium)
- Xvfb virtual display server
</key_technical_concepts>

<code_architecture>
**Architecture Overview:**
- FastAPI backend manages scan lifecycle and browser automation
- ScanRunner class orchestrates Playwright browser with Xvfb when watch mode enabled
- Background tasks run scans asynchronously while SSE streams progress
- Screenshots saved to filesystem, served via dedicated endpoint
- React frontend consumes SSE stream and displays real-time updates
- MongoDB stores scan metadata, page visits, and issues

**Data Flow:**
1. User submits scan config → POST /api/scans creates Scan document
2. Background task spawns ScanRunner with optional Xvfb process
3. Playwright browser visits pages, captures screenshots, detects issues
4. Events emitted to SSE queue → streamed to frontend
5. Screenshots saved to /app/storage/{scan_id}/pages/
6. Frontend requests screenshots via GET /api/scans/{scan_id}/screenshots/{filename}
7. Filters change → useEffect triggers GET /api/scans/{scan_id}/issues with query params

**Files Modified:**

**/app/backend/scanner.py** (Modified)
- Purpose: Core scanning engine with Playwright automation
- Changes made:
  - Added import: subprocess, signal for process management
  - Added instance variables: xvfb_process, browser, original_display
  - Modified run() method to start/stop Xvfb when watch_mode=true
  - Set DISPLAY=:99 environment variable for headed browser
  - Added _cleanup() method for resource management
  - Restore original DISPLAY or delete if none existed
  - Enhanced error handling with proper re-raising
  - Added finally block to ensure cleanup always runs
- Key functions:
  - run(): Manages Xvfb lifecycle and browser launch
  - _cleanup(): Terminates Xvfb, closes browser, restores environment
  - cancel(): Calls _cleanup() for graceful cancellation
- Dependencies: subprocess for Xvfb process management

**/app/backend/server.py** (Modified)
- Purpose: FastAPI application with routes and SSE
- Changes made:
  - Added screenshot serving endpoint before report endpoints
  - Enhanced run_scan_task() error handling with traceback logging
  - Added print statements for debugging scan failures
- Key functions added:
  - get_screenshot(scan_id, filename): Serves PNG files with validation
    - Validates filename to prevent directory traversal
    - Returns FileResponse with image/png media type
    - Returns 404 if screenshot not found
- Dependencies: No new dependencies

**/app/frontend/src/pages/ScanDetailsPage.js** (Modified)
- Purpose: Real-time scan monitoring and results display
- Changes made:
  - Fixed screenshot URL to use new endpoint format
  - Changed from: `${BACKEND_URL}/storage/${scanId}/${path}`
  - Changed to: `${BACKEND_URL}/api/scans/${scanId}/screenshots/${filename}`
  - Used .split('/').pop() to extract filename from path
  - Added useEffect hook to refetch issues when filters change
  - Added optional chaining for scan.stats (scan.stats?.pages_visited)
  - Added ternary operators for safe duration calculation
- Key functions modified:
  - fetchIssues(): Now respects categoryFilter, severityFilter, searchQuery
  - New useEffect: Triggers on [categoryFilter, severityFilter, searchQuery] changes
- Dependencies: No new dependencies

**/app/backend/.env** (No changes)
- Existing: PLAYWRIGHT_BROWSERS_PATH=/pw-browsers
- Existing: MONGO_URL, DB_NAME, CORS_ORIGINS

**Infrastructure Changes:**

**/pw-browsers/chromium-1187/** (Created)
- Full Chromium browser installed (175.4 MB download)
- Required for watch mode (headed browser)
- Previously only chromium_headless_shell-1187 existed

**System Packages:**
- Xvfb already installed (2:21.1.7-3+deb12u11)
- No additional system packages required
</code_architecture>

<pending_tasks>
**Phase 3 - V1 MVP Completion (Not Started):**
1. Test report.zip download functionality end-to-end
2. Build Page Timeline component with thumbnail strip
3. Implement pagination UI controls for issues table (backend ready)
4. Add loading states and skeleton loaders throughout UI
5. Create empty states with helpful messages and actions
6. Build error boundaries for React components
7. Test and fix mobile responsiveness comprehensively
8. Verify issue drawer zoom/pan controls work correctly
9. Add keyboard shortcuts (Esc to close, arrows to navigate)
10. Call testing agent for comprehensive Phase 3 validation

**Phase 4 - Feature Expansion (Not Started):**
1. Integrate axe-core for accessibility scanning
2. Implement layout heuristics (offscreen CTAs, overflow detection)
3. Add detailed performance metrics (LCP, CLS, TTFB, INP)
4. Implement full network request tracking with status codes
5. Add authentication flow support with login automation
6. Implement robots.txt parsing and respect
7. Add charts for severity distribution (Recharts)
8. Create network tab in issue drawer
9. Enhance keyboard accessibility throughout app

**Phase 5 - Hardening (Not Started):**
1. Implement concurrency controls for multiple scans
2. Add robust SSE flushing with backpressure handling
3. Implement structured logging with structlog
4. Add retry logic with tenacity
5. Enforce destructive action denylist
6. Implement rate limiting per IP/user
7. Add resource usage monitoring
8. Write comprehensive test suite (pytest, React Testing Library)
9. Create documentation (README, API docs, usage guide)
10. Security audit and penetration testing

**Known Issues Not Fixed:**
- Report.zip generation implemented but needs end-to-end verification
- Mobile responsiveness basic but needs comprehensive testing and fixes
- No automated tests written yet
- No pagination UI (backend supports it)
- Performance metrics basic (only load time >8000ms threshold)
</pending_tasks>

<current_work>
**Features Now Working:**

Backend (FastAPI):
✅ Scan creation and management (create, get, list)
✅ Background task execution for long-running scans
✅ Playwright browser automation in both headless and headed modes
✅ Watch mode with Xvfb virtual display (DISPLAY=:99)
✅ BFS page exploration with configurable limits
✅ URL validation with SSRF protection
✅ URL normalization and deduplication
✅ Issue detection:
  - JavaScript errors (page error events)
  - Console errors (console error logs)
  - HTTP errors (4xx/5xx status codes)
  - Failed resources (request failed events)
  - Performance issues (load time > 8000ms)
✅ Screenshot capture (full-page PNG per visit)
✅ Screenshot serving via GET /api/scans/{scan_id}/screenshots/{filename}
✅ MongoDB storage with async motor driver
✅ SSE streaming with multiple event types
✅ Report generation (report.json created)
✅ Report.zip generation (implemented, needs testing)
✅ Cancel scan functionality with cleanup
✅ Test site with 5 pages (/api/testsite/*)
✅ Health check endpoint
✅ CORS configured for frontend
✅ Resource cleanup (browser, Xvfb, environment variables)
✅ Error handling with traceback logging

Frontend (React):
✅ Home page with scan configuration form
✅ Form fields: URL, depth, pages, runtime, device
✅ Toggles: same-origin, respect-robots, watch-mode
✅ Auth accordion for credentials (UI only, not wired to scanner)
✅ localStorage persistence for form preferences
✅ Recent scans list with status badges
✅ Scan details page with real-time updates
✅ Live log panel with SSE connection
✅ Auto-scrolling log with color-coded messages
✅ Stats cards (pages, issues, duration) with null safety
✅ Issues table with severity badges
✅ Category filter dropdown (connected to backend)
✅ Severity filter dropdown (connected to backend)
✅ Search input (connected to backend)
✅ Download buttons (JSON/ZIP) when scan complete
✅ Cancel button when scan running
✅ Issue drawer with screenshot display
✅ Screenshot viewer with zoom controls (UI ready)
✅ Tabs for Details/Console/Steps
✅ Toast notifications on scan start
✅ Design system fully applied (colors, fonts, spacing)
✅ React Router with / and /scan/:id routes
✅ All data-testid attributes present

Database:
✅ MongoDB connection established
✅ Collections: scans, page_visits, issues
✅ Indexes: created_at (desc), scan_id
✅ Async operations with motor
✅ Proper error handling in database layer

Configuration:
✅ Environment variables configured correctly
✅ Playwright browsers installed at /pw-browsers/chromium-1187
✅ Xvfb installed and functional
✅ Supervisor managing backend and frontend processes
✅ Backend on port 8001, frontend on port 3000
✅ Nginx routing /api/* to backend

**Test Results (Validated):**
- Headless scan (watch_mode=false): 6 pages, 4 issues, 4.4s ✅
- Headed scan (watch_mode=true): 5 pages, 2 issues, 5.1s ✅
- Screenshot endpoint: Serving 23KB PNG files correctly ✅
- Frontend loads without JavaScript errors ✅
- Issue drawer opens and displays screenshots ✅
- Category filter triggers backend API call ✅
- Severity filter triggers backend API call ✅
- Search query triggers backend API call ✅
- No X server errors in logs ✅
- Xvfb process cleanup verified ✅
- DISPLAY environment variable restored correctly ✅

**Build and Deployment Status:**
✅ Backend: Running on port 8001 via supervisor
✅ Frontend: Compiled successfully with warnings (source map issues from react-zoom-pan-pinch, non-blocking)
✅ Services: Both frontend and backend running stable
✅ No blocking errors in logs
✅ Application accessible at https://webglitch-1.preview.emergentagent.com
⚠️ Production deployment not configured (no Docker, CI/CD)

**Known Limitations:**
- Watch mode only works in container with Xvfb (cannot display actual browser to user)
- Authentication form present but not wired to scanner
- Accessibility scanning not implemented (axe-core not integrated)
- Performance metrics basic (only slow page load detection)
- Network tab not implemented
- Charts not implemented
- Page timeline not implemented
- Pagination UI not implemented (backend supports it)
- Mobile responsiveness basic but functional
- No automated tests
- No rate limiting
- No concurrency controls
</current_work>

<optional_next_step>
**Immediate Priority: Phase 3 Completion**

1. **Test Report.zip Download** (15 minutes)
   - Verify ZIP contains report.json and all screenshots
   - Test download via frontend button
   - Validate ZIP structure matches documentation

2. **Build Page Timeline Component** (1-2 hours)
   - Create thumbnail strip showing all visited pages
   - Display page URL and timestamp on hover
   - Make thumbnails clickable to filter issues by page
   - Use existing screenshots from /api/scans/{scan_id}/screenshots/

3. **Implement Pagination UI** (30 minutes)
   - Add pagination controls to issues table
   - Backend already supports page/limit query params
   - Display "Showing X-Y of Z issues"
   - Add page size selector (25, 50, 100)

4. **Add Loading States** (30 minutes)
   - Skeleton loaders for issues table while fetching
   - Loading spinner for screenshot images
   - Disable filters during fetch operations
   - Show progress indicator during scan creation

5. **Call Testing Agent** (1 hour)
   - Comprehensive end-to-end validation of all features
   - Test both headless and watch mode scans
   - Verify all filters, pagination, downloads work
   - Test cancel functionality and cleanup
   - Validate mobile responsiveness
   - Generate test report and fix any discovered bugs

After Phase 3 completion, proceed to Phase 4 (Feature Expansion) starting with axe-core accessibility integration.
</optional_next_step>