import asyncio
import os
import time
import subprocess
import signal
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
import zipfile
import io

from playwright.async_api import async_playwright, Page, Browser
from browser_use import Agent

from models import Scan, PageVisit, Issue, ConsoleEntry, RequestEntry, IssueEvidence
from database import db
from utils import URLValidator, URLNormalizer, ActionSafetyChecker, slugify

# Agentic imports (conditional on feature flag)
try:
    from agents.agentic.config import get_agentic_enabled, get_top_k_actions
    from agents.agentic.spa_hooks import attach_spa_hooks, capture_state_snapshot
    from agents.agentic.state_model import capture_state
    from agents.agentic.graph import save_state, save_edge
    from agents.agentic.actions import discover_actions, rank_action, execute_action
    from agents.agentic.assertions import run_all_assertions
    from agents.agentic.planner import Planner
    AGENTIC_AVAILABLE = True
except ImportError as e:
    print(f"[Scanner] Agentic modules not available: {e}")
    AGENTIC_AVAILABLE = False


class ScanRunner:
    def __init__(self, scan: Scan):
        self.scan = scan
        self.scan_id = scan.id
        self.storage_dir = Path(f"/app/storage/{self.scan_id}")
        self.pages_dir = self.storage_dir / "pages"
        self.issues_dir = self.storage_dir / "issues"
        self.visited_urls = set()
        self.url_queue = []
        self.pages_visited = 0
        self.issues_found = 0
        self.start_time = time.time()
        self.canceled = False
        self.xvfb_process = None
        self.browser = None
        self.original_display = None
        
        # Event queue for SSE
        self.event_queue = asyncio.Queue()
        
        # Agentic state (additive)
        self.agentic_enabled = AGENTIC_AVAILABLE and get_agentic_enabled() if AGENTIC_AVAILABLE else False
        self.visited_states = set()
        self.states_discovered = 0
        self.actions_executed = 0
        self.flows_attempted = 0
        self.flows_completed = 0
        self.planner = None
        self.api_events = []  # Track API requests for assertions
        
    async def emit_event(self, event_type: str, data: Dict[str, Any]):
        """Emit an event to the SSE stream"""
        await self.event_queue.put({"type": event_type, "data": data})
    
    async def setup(self):
        """Create storage directories"""
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.pages_dir.mkdir(exist_ok=True)
        self.issues_dir.mkdir(exist_ok=True)
    
    async def _handle_spa_event(self, payload: Dict[str, Any]):
        """Handle SPA route/DOM change events (agentic)"""
        try:
            reason = payload.get("reason", "unknown")
            url = payload.get("url", "")
            await self.emit_event("progress", {
                "msg": f"SPA event: {reason} at {url}"
            })
        except Exception as e:
            print(f"[Scanner] Error handling SPA event: {e}")
    
    async def run(self):
        """Main scan execution"""
        try:
            await self.setup()
            await db.update_scan(self.scan_id, {"status": "running"})
            await self.emit_event("progress", {"msg": "Starting scan..."})
            
            # Debug agentic mode
            if self.agentic_enabled:
                await self.emit_event("progress", {"msg": "⚡ Agentic mode: ENABLED"})
            
            # Validate start URL
            is_valid, error = URLValidator.validate_url(self.scan.input.url)
            if not is_valid:
                raise ValueError(error)
            
            # Start Xvfb if watch mode is enabled
            self.original_display = os.environ.get('DISPLAY')
            if self.scan.input.watch_mode:
                await self.emit_event("progress", {"msg": "Starting virtual display for watch mode..."})
                self.xvfb_process = subprocess.Popen(
                    ['Xvfb', ':99', '-screen', '0', '1920x1080x24'],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                os.environ['DISPLAY'] = ':99'
                await asyncio.sleep(1)  # Give Xvfb time to start
            
            # Launch browser
            async with async_playwright() as p:
                self.browser = await p.chromium.launch(
                    headless=not self.scan.input.watch_mode,
                    args=['--no-sandbox', '--disable-dev-shm-usage']
                )
                
                # Set device
                device = None
                if self.scan.input.device == "mobile":
                    device = p.devices["iPhone 12"]
                
                context = await self.browser.new_context(
                    viewport={"width": 1366, "height": 768} if not device else None,
                    **({} if not device else {"user_agent": device["user_agent"], "viewport": device["viewport"]})
                )
                
                page = await context.new_page()
                
                # Attach agentic SPA hooks (if enabled)
                if self.agentic_enabled:
                    try:
                        await attach_spa_hooks(page, self._handle_spa_event)
                        await self.emit_event("progress", {"msg": "Agentic mode: SPA hooks attached"})
                    except Exception as e:
                        print(f"[Scanner] Failed to attach SPA hooks: {e}")
                
                # Start exploration
                await self.emit_event("progress", {"msg": f"Navigating to {self.scan.input.url}"})
                
                # Use agentic exploration if enabled, otherwise use traditional crawl
                if self.agentic_enabled:
                    await self.explore_agentic(page, self.scan.input.url)
                else:
                    await self.explore_page(page, self.scan.input.url, depth=0)
                
                await self.browser.close()
                self.browser = None
            
            # Finalize
            duration_ms = int((time.time() - self.start_time) * 1000)
            
            # Build stats update (additive)
            stats_update = {
                "status": "done" if not self.canceled else "canceled",
                "stats.pages_visited": self.pages_visited,
                "stats.issues_found": self.issues_found,
                "stats.duration_ms": duration_ms,
            }
            
            # Add agentic stats if enabled
            if self.agentic_enabled:
                stats_update.update({
                    "stats.states_discovered": self.states_discovered,
                    "stats.actions_executed": self.actions_executed,
                    "stats.flows_attempted": self.flows_attempted,
                    "stats.flows_completed": self.flows_completed,
                })
            
            await db.update_scan(self.scan_id, stats_update)
            
            # Generate reports
            await self.generate_reports()
            
            await self.emit_event("finished", {
                "stats": {
                    "pages_visited": self.pages_visited,
                    "issues_found": self.issues_found,
                    "duration_ms": duration_ms,
                }
            })
            
        except Exception as e:
            error_msg = str(e)
            await db.update_scan(self.scan_id, {"status": "error", "error": error_msg})
            await self.emit_event("error", {"message": error_msg})
            # Re-raise to ensure proper logging in server.py
            raise
        finally:
            # Cleanup
            await self._cleanup()
    

    async def explore_agentic(self, page: Page, start_url: str):
        """Agentic exploration with planner, actions, and assertions"""
        try:
            # Initialize planner
            self.planner = Planner(max_queue_size=100)
            top_k = get_top_k_actions()
            
            await self.emit_event("progress", {"msg": "🤖 Starting agentic exploration"})
            
            # Visit start URL
            await page.goto(start_url, wait_until="networkidle", timeout=30000)
            self.pages_visited += 1
            
            # Capture initial state
            initial_state = await capture_state(page)
            state_id = initial_state["state_id"]
            
            # Save initial state
            await save_state(self.scan_id, initial_state)
            self.visited_states.add(state_id)
            self.states_discovered += 1
            
            # Discover actions on start page
            actions = await discover_actions(page, max_actions=50)
            ranked_actions = sorted(actions, key=rank_action, reverse=True)
            
            # Push initial state to planner
            self.planner.push_state(
                state_id=state_id,
                url=start_url,
                depth=0,
                actions=ranked_actions[:top_k],
                metadata=initial_state
            )
            
            # Main agentic loop
            while not self.planner.is_empty() and not self.canceled:
                # Check limits
                if self.pages_visited >= self.scan.input.max_pages:
                    await self.emit_event("progress", {"msg": "Max pages reached"})
                    break
                
                if (time.time() - self.start_time) > self.scan.input.max_runtime_sec:
                    await self.emit_event("progress", {"msg": "Max runtime reached"})
                    break
                
                # Pop best state from planner
                state_score = self.planner.pop_best_state()
                if not state_score:
                    break
                
                current_state_id = state_score.state_id
                current_url = state_score.url
                current_depth = state_score.depth
                available_actions = state_score.actions
                
                await self.emit_event("progress", {
                    "msg": f"Exploring state {current_state_id[:8]}... (depth {current_depth})"
                })
                
                # Execute top actions
                for action in available_actions[:top_k]:
                    if self.canceled:
                        break
                    
                    self.flows_attempted += 1
                    
                    try:
                        # Capture before state
                        before_snapshot = await capture_state(page)
                        before_snapshot["scan_id"] = self.scan_id
                        
                        # Execute action
                        await self.emit_event("progress", {
                            "msg": f"🎯 Executing: {action.action_type} on '{action.label[:30]}...'"
                        })
                        
                        result = await execute_action(page, action, timeout_ms=5000)
                        self.actions_executed += 1
                        self.planner.record_action(action.selector)
                        
                        if not result["success"]:
                            await self.emit_event("progress", {
                                "msg": f"⚠️ Action failed: {result.get('error', 'Unknown')}"
                            })
                            continue
                        
                        # Wait for any changes
                        await asyncio.sleep(0.5)
                        
                        # Capture after state
                        after_snapshot = await capture_state(page)
                        after_snapshot["scan_id"] = self.scan_id
                        after_state_id = after_snapshot["state_id"]
                        
                        # Save new state if novel
                        if after_state_id not in self.visited_states:
                            await save_state(self.scan_id, after_snapshot)
                            self.visited_states.add(after_state_id)
                            self.states_discovered += 1
                            self.flows_completed += 1
                        
                        # Save event edge
                        await save_edge(self.scan_id, {
                            "from_state": current_state_id,
                            "to_state": after_state_id,
                            "action_type": action.action_type,
                            "action_label": action.label,
                            "action_selector": action.selector,
                            "success": True,
                            "screenshot_path": after_snapshot.get("phash", ""),
                            "timestamp": datetime.now(timezone.utc)
                        })
                        
                        # Run assertions
                        context = {
                            "timeout_ms": 3000,
                            "api_events": self.api_events
                        }
                        assertion_issues = await run_all_assertions(
                            page, before_snapshot, after_snapshot, context
                        )
                        
                        # Save assertion issues
                        for issue in assertion_issues:
                            issue.scan_id = self.scan_id
                            issue.evidence.screenshot_path = after_snapshot.get("phash", "")
                            await db.create_issue(issue)
                            self.issues_found += 1
                            
                            await self.emit_event("issue", {
                                "category": issue.category,
                                "severity": issue.severity,
                                "title": issue.title
                            })
                        
                        # Discover actions on new state
                        if after_state_id not in self.visited_states or current_depth < self.scan.input.max_depth:
                            new_actions = await discover_actions(page, max_actions=50)
                            ranked_new = sorted(new_actions, key=rank_action, reverse=True)
                            
                            # Push new state to planner
                            self.planner.push_state(
                                state_id=after_state_id,
                                url=page.url,
                                depth=current_depth + 1,
                                actions=ranked_new[:top_k],
                                metadata=after_snapshot
                            )
                        
                    except Exception as e:
                        await self.emit_event("progress", {
                            "msg": f"⚠️ Error executing action: {str(e)}"
                        })
                        print(f"[Scanner] Action execution error: {e}")
                        import traceback
                        traceback.print_exc()
            
            # Update planner stats
            planner_stats = self.planner.get_stats()
            await self.emit_event("progress", {
                "msg": f"✅ Agentic exploration complete: {planner_stats}"
            })
            
        except Exception as e:
            await self.emit_event("error", {"message": f"Agentic exploration failed: {str(e)}"})
            print(f"[Scanner] Agentic exploration error: {e}")
            import traceback
            traceback.print_exc()

    async def explore_page(self, page: Page, url: str, depth: int):
        """Explore a single page and extract issues"""
        if self.canceled:
            return
        
        # Check limits
        if depth > self.scan.input.max_depth:
            return
        if self.pages_visited >= self.scan.input.max_pages:
            return
        if (time.time() - self.start_time) > self.scan.input.max_runtime_sec:
            await self.emit_event("progress", {"msg": "Max runtime reached"})
            return
        
        # Normalize and check if already visited
        normalized_url = URLNormalizer.normalize(url)
        if normalized_url in self.visited_urls:
            return
        self.visited_urls.add(normalized_url)
        self.pages_visited += 1
        
        await self.emit_event("progress", {"msg": f"Visiting {url} (depth={depth})"})
        
        # Track console and requests
        console_logs = []
        requests_log = []
        js_errors = []
        
        page.on("console", lambda msg: console_logs.append(ConsoleEntry(
            type=msg.type,
            msg=msg.text
        )))
        
        page.on("pageerror", lambda err: js_errors.append(str(err)))
        
        page.on("requestfailed", lambda req: requests_log.append(RequestEntry(
            url=req.url,
            status=None,
            failed=True
        )))
        
        # Navigate
        page_start = time.time()
        try:
            response = await page.goto(url, wait_until="networkidle", timeout=30000)
            status_code = response.status if response else None
            
            # Capture state after navigation (agentic)
            if self.agentic_enabled:
                try:
                    print(f"[Scanner] Agentic mode active, capturing state for {url}")
                    state = await capture_state(page)
                    state_id = state["state_id"]
                    print(f"[Scanner] State captured: {state_id}")
                    
                    # Track unique states
                    if state_id not in self.visited_states:
                        self.visited_states.add(state_id)
                        self.states_discovered += 1
                        await save_state(self.scan_id, state)
                        print(f"[Scanner] State saved to database: {state_id}")
                        await self.emit_event("progress", {
                            "msg": f"State discovered: {state_id[:8]}... ({self.states_discovered} total)"
                        })
                except Exception as e:
                    print(f"[Scanner] Error capturing state: {e}")
                    import traceback
                    traceback.print_exc()
            
            # Check for HTTP errors
            if status_code and status_code >= 400:
                await self._create_http_issue(url, status_code)
            
        except Exception as e:
            await self.emit_event("progress", {"msg": f"Error loading {url}: {str(e)}"})
            status_code = None
        
        page_duration = int((time.time() - page_start) * 1000)
        
        # Take screenshot
        slug = slugify(url)
        screenshot_path = f"pages/{slug}_{self.pages_visited}.png"
        screenshot_full_path = self.pages_dir / f"{slug}_{self.pages_visited}.png"
        await page.screenshot(path=str(screenshot_full_path), full_page=True)
        
        # Check JS errors
        for error in js_errors:
            await self._create_js_issue(url, error)
        
        # Check console errors
        for log in console_logs:
            if log.type == "error":
                await self._create_console_issue(url, log.msg, screenshot_path)
        
        # Check failed requests
        for req in requests_log:
            if req.failed or (req.status and req.status >= 400):
                await self._create_resource_issue(url, req.url, req.status, screenshot_path)
        
        # Check performance
        if page_duration > 8000:
            await self._create_performance_issue(url, page_duration, screenshot_path)
        
        # Save page visit
        page_visit = PageVisit(
            scan_id=self.scan_id,
            url=url,
            status_code=status_code,
            duration_ms=page_duration,
            console=console_logs,
            requests=requests_log,
            screenshot_path=screenshot_path,
        )
        await db.create_page_visit(page_visit)
        await self.emit_event("page", page_visit.model_dump(mode="json"))
        
        # Extract links for further exploration (BFS)
        if depth < self.scan.input.max_depth:
            try:
                links = await page.evaluate("""
                    () => {
                        const anchors = Array.from(document.querySelectorAll('a[href]'));
                        return anchors.map(a => a.href).filter(href => href && href.startsWith('http'));
                    }
                """)
                
                for link in links:
                    # Validate
                    is_valid, _ = URLValidator.validate_url(link)
                    if not is_valid:
                        continue
                    
                    # Check same origin if required
                    if self.scan.input.same_origin_only:
                        if not URLNormalizer.is_same_origin(self.scan.input.url, link):
                            continue
                    
                    # Add to queue
                    normalized_link = URLNormalizer.normalize(link)
                    if normalized_link not in self.visited_urls:
                        self.url_queue.append((link, depth + 1))
            except Exception as e:
                await self.emit_event("progress", {"msg": f"Error extracting links: {str(e)}"})
        
        # Process next URLs in queue (BFS)
        while self.url_queue and not self.canceled:
            next_url, next_depth = self.url_queue.pop(0)
            await self.explore_page(page, next_url, next_depth)
    
    async def _create_http_issue(self, url: str, status_code: int):
        issue = Issue(
            scan_id=self.scan_id,
            page_url=url,
            category="http",
            severity="high" if status_code >= 500 else "medium",
            title=f"HTTP {status_code} Error",
            description=f"Page returned {status_code} status code",
            repro_steps=[f"Navigate to {url}"],
        )
        await db.create_issue(issue)
        self.issues_found += 1
        await self.emit_event("issue", issue.model_dump(mode="json"))
    
    async def _create_console_issue(self, url: str, msg: str, screenshot_path: str):
        issue = Issue(
            scan_id=self.scan_id,
            page_url=url,
            category="console",
            severity="medium",
            title="Console Error",
            description=f"Console error detected: {msg[:200]}",
            repro_steps=[f"Navigate to {url}", "Open browser console"],
            evidence=IssueEvidence(console_excerpt=msg, screenshot_path=screenshot_path),
        )
        await db.create_issue(issue)
        self.issues_found += 1
        await self.emit_event("issue", issue.model_dump(mode="json"))
    
    async def _create_resource_issue(self, url: str, resource_url: str, status: Optional[int], screenshot_path: str):
        issue = Issue(
            scan_id=self.scan_id,
            page_url=url,
            category="resource",
            severity="low",
            title=f"Failed Resource: {status or 'Network Error'}",
            description=f"Failed to load resource: {resource_url}",
            repro_steps=[f"Navigate to {url}", "Check network tab"],
            evidence=IssueEvidence(request_url=resource_url, screenshot_path=screenshot_path),
        )
        await db.create_issue(issue)
        self.issues_found += 1
        await self.emit_event("issue", issue.model_dump(mode="json"))
    
    async def _create_performance_issue(self, url: str, duration_ms: int, screenshot_path: str):
        issue = Issue(
            scan_id=self.scan_id,
            page_url=url,
            category="performance",
            severity="medium",
            title="Slow Page Load",
            description=f"Page took {duration_ms}ms to load (threshold: 8000ms)",
            repro_steps=[f"Navigate to {url}", "Measure load time"],
            evidence=IssueEvidence(screenshot_path=screenshot_path),
            metadata={"duration_ms": duration_ms},
        )
        await db.create_issue(issue)
        self.issues_found += 1
        await self.emit_event("issue", issue.model_dump(mode="json"))
    
    async def _create_js_issue(self, url: str, error: str):
        issue = Issue(
            scan_id=self.scan_id,
            page_url=url,
            category="js",
            severity="high",
            title="JavaScript Error",
            description=f"Unhandled JS error: {error[:200]}",
            repro_steps=[f"Navigate to {url}"],
            evidence=IssueEvidence(console_excerpt=error),
        )
        await db.create_issue(issue)
        self.issues_found += 1
        await self.emit_event("issue", issue.model_dump(mode="json"))
    
    async def generate_reports(self):
        """Generate report.json and report.zip"""
        # Get all data
        scan = await db.get_scan(self.scan_id)
        pages = await db.get_page_visits(self.scan_id, limit=1000)
        issues = await db.get_issues(self.scan_id, limit=1000)
        
        report = {
            "scan": scan.model_dump(mode="json"),
            "pages": [p.model_dump(mode="json") for p in pages],
            "issues": [i.model_dump(mode="json") for i in issues],
        }
        
        # Save JSON
        report_json_path = self.storage_dir / "report.json"
        with open(report_json_path, "w") as f:
            json.dump(report, f, indent=2, default=str)
        
        # Create ZIP
        report_zip_path = self.storage_dir / "report.zip"
        with zipfile.ZipFile(report_zip_path, "w") as zipf:
            # Add JSON
            zipf.write(report_json_path, "report.json")
            
            # Add screenshots
            for screenshot_file in self.pages_dir.glob("*.png"):
                zipf.write(screenshot_file, f"screenshots/{screenshot_file.name}")
    
    async def cancel(self):
        """Cancel the scan"""
        self.canceled = True
        await self.emit_event("progress", {"msg": "Scan canceled by user"})
        await self._cleanup()
    
    async def _cleanup(self):
        """Cleanup resources"""
        # Close browser if still open
        if self.browser:
            try:
                await self.browser.close()
            except Exception:
                pass
            self.browser = None
        
        # Stop Xvfb if running
        if self.xvfb_process:
            try:
                self.xvfb_process.terminate()
                self.xvfb_process.wait(timeout=5)
            except Exception:
                try:
                    self.xvfb_process.kill()
                except Exception:
                    pass
            self.xvfb_process = None
        
        # Restore original DISPLAY
        if self.original_display is not None:
            os.environ['DISPLAY'] = self.original_display
        elif 'DISPLAY' in os.environ:
            del os.environ['DISPLAY']
