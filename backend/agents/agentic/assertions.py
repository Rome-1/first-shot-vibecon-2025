"""
Rich assertions for detecting UI/state issues.
Detects no-ops, state desync, stale renders, and missing validation.
"""
from typing import Dict, Any, Optional, List
from playwright.async_api import Page
from models import Issue, IssueEvidence
from datetime import datetime, timezone


async def assert_meaningful_change(
    page: Page,
    before: Dict[str, Any],
    after: Dict[str, Any],
    timeout_ms: int = 3000
) -> Optional[Issue]:
    """
    Assert that an action caused a meaningful change.
    Detects no-ops (actions that don't change state).
    
    Args:
        page: Playwright page instance
        before: State snapshot before action
        after: State snapshot after action
        timeout_ms: How long to wait for changes
        
    Returns:
        Issue if no-op detected, None otherwise
    """
    try:
        # Compare states
        url_changed = before.get("url") != after.get("url")
        title_changed = before.get("title") != after.get("title")
        content_changed = before.get("content_hash") != after.get("content_hash")
        state_id_changed = before.get("state_id") != after.get("state_id")
        
        # If nothing changed, it's a no-op
        if not (url_changed or title_changed or content_changed or state_id_changed):
            return Issue(
                scan_id=before.get("scan_id", ""),
                page_url=before.get("url", ""),
                category="noop",
                severity="medium",
                title="No-op Action Detected",
                description=f"Action did not produce any visible change. URL, title, and content remained identical after {timeout_ms}ms.",
                repro_steps=[
                    f"Navigate to {before.get('url')}",
                    f"Perform action on element",
                    "Observe that page state does not change"
                ],
                evidence=IssueEvidence(
                    screenshot_path=after.get("screenshot_path", ""),
                    console_logs=[],
                    requests=[]
                ),
                metadata={
                    "before_state_id": before.get("state_id"),
                    "after_state_id": after.get("state_id"),
                    "timeout_ms": timeout_ms
                }
            )
        
        return None
        
    except Exception as e:
        print(f"[Assertions] Error in assert_meaningful_change: {e}")
        return None


async def assert_state_sync(
    page: Page,
    before: Dict[str, Any],
    after: Dict[str, Any],
    api_events: List[Dict[str, Any]]
) -> Optional[Issue]:
    """
    Assert that successful API calls result in UI updates.
    Detects state desync (2xx response but UI unchanged).
    
    Args:
        page: Playwright page instance
        before: State before action
        after: State after action
        api_events: List of API requests/responses
        
    Returns:
        Issue if desync detected, None otherwise
    """
    try:
        # Check if there was a successful mutation request
        successful_mutation = False
        for event in api_events:
            method = event.get("method", "").upper()
            status = event.get("status", 0)
            
            # Mutation methods with 2xx response
            if method in ["POST", "PUT", "PATCH", "DELETE"] and 200 <= status < 300:
                successful_mutation = True
                break
        
        if not successful_mutation:
            return None
        
        # Check if UI changed
        content_changed = before.get("content_hash") != after.get("content_hash")
        state_changed = before.get("state_id") != after.get("state_id")
        
        # If API succeeded but UI didn't change, it's a desync
        if not (content_changed or state_changed):
            return Issue(
                scan_id=before.get("scan_id", ""),
                page_url=before.get("url", ""),
                category="state_desync",
                severity="high",
                title="State Desynchronization Detected",
                description="API request completed successfully (2xx) but UI did not update to reflect the change. This indicates the frontend is not properly syncing with backend state.",
                repro_steps=[
                    f"Navigate to {before.get('url')}",
                    "Trigger action that makes API call",
                    "Observe successful API response",
                    "Notice UI does not update"
                ],
                evidence=IssueEvidence(
                    screenshot_path=after.get("screenshot_path", ""),
                    console_logs=[],
                    requests=[{
                        "method": event.get("method"),
                        "url": event.get("url"),
                        "status": event.get("status")
                    } for event in api_events if event.get("method") in ["POST", "PUT", "PATCH", "DELETE"]]
                ),
                metadata={
                    "api_events": len(api_events),
                    "before_state_id": before.get("state_id"),
                    "after_state_id": after.get("state_id")
                }
            )
        
        return None
        
    except Exception as e:
        print(f"[Assertions] Error in assert_state_sync: {e}")
        return None


async def assert_routing(
    page: Page,
    before: Dict[str, Any],
    after: Dict[str, Any],
    timeout_ms: int = 2000
) -> Optional[Issue]:
    """
    Assert that route changes result in content updates.
    Detects stale renders (URL/title changed but content didn't).
    
    Args:
        page: Playwright page instance
        before: State before navigation
        after: State after navigation
        timeout_ms: How long to wait for content update
        
    Returns:
        Issue if stale render detected, None otherwise
    """
    try:
        url_changed = before.get("url") != after.get("url")
        title_changed = before.get("title") != after.get("title")
        content_changed = before.get("content_hash") != after.get("content_hash")
        
        # If URL or title changed but content didn't, it's a stale render
        if (url_changed or title_changed) and not content_changed:
            return Issue(
                scan_id=before.get("scan_id", ""),
                page_url=after.get("url", ""),
                category="stale_render",
                severity="high",
                title="Stale Render Detected",
                description=f"Route changed (URL or title updated) but main content did not update within {timeout_ms}ms. This often indicates a broken SPA router or failed data fetch.",
                repro_steps=[
                    f"Navigate from {before.get('url')}",
                    f"To {after.get('url')}",
                    "Observe URL/title changes but content remains stale"
                ],
                evidence=IssueEvidence(
                    screenshot_path=after.get("screenshot_path", ""),
                    console_logs=[],
                    requests=[]
                ),
                metadata={
                    "before_url": before.get("url"),
                    "after_url": after.get("url"),
                    "before_title": before.get("title"),
                    "after_title": after.get("title"),
                    "content_hash": after.get("content_hash"),
                    "timeout_ms": timeout_ms
                }
            )
        
        return None
        
    except Exception as e:
        print(f"[Assertions] Error in assert_routing: {e}")
        return None


async def assert_form_validation(page: Page, scan_id: str, page_url: str) -> Optional[Issue]:
    """
    Assert that forms show validation errors for invalid input.
    Detects missing validation (required fields submitted blank without errors).
    
    Args:
        page: Playwright page instance
        scan_id: Current scan ID
        page_url: Current page URL
        
    Returns:
        Issue if missing validation detected, None otherwise
    """
    try:
        # Check for visible error messages or aria-invalid
        has_errors = await page.evaluate("""
            () => {
                // Look for common error indicators
                const errorSelectors = [
                    '[aria-invalid="true"]',
                    '.error', '.error-message', '.field-error',
                    '[role="alert"]',
                    '.invalid', '.is-invalid'
                ];
                
                for (const sel of errorSelectors) {
                    const elements = document.querySelectorAll(sel);
                    for (const el of elements) {
                        const style = window.getComputedStyle(el);
                        if (style.display !== 'none' && style.visibility !== 'hidden') {
                            return true;
                        }
                    }
                }
                
                return false;
            }
        """)
        
        # If no error indicators found, validation might be missing
        if not has_errors:
            # Check if there are required fields
            has_required = await page.evaluate("""
                () => {
                    const required = document.querySelectorAll('[required], [aria-required="true"]');
                    return required.length > 0;
                }
            """)
            
            if has_required:
                return Issue(
                    scan_id=scan_id,
                    page_url=page_url,
                    category="missing_validation",
                    severity="medium",
                    title="Missing Form Validation",
                    description="Form with required fields did not show validation errors after submission with blank inputs. Users may submit invalid data.",
                    repro_steps=[
                        f"Navigate to {page_url}",
                        "Locate form with required fields",
                        "Submit form without filling required fields",
                        "Observe no visible error messages"
                    ],
                    evidence=IssueEvidence(
                        screenshot_path="",
                        console_logs=[],
                        requests=[]
                    ),
                    metadata={
                        "has_required_fields": has_required,
                        "has_error_indicators": has_errors
                    }
                )
        
        return None
        
    except Exception as e:
        print(f"[Assertions] Error in assert_form_validation: {e}")
        return None


async def run_all_assertions(
    page: Page,
    before: Dict[str, Any],
    after: Dict[str, Any],
    context: Dict[str, Any]
) -> List[Issue]:
    """
    Run all assertions and collect issues.
    
    Args:
        page: Playwright page instance
        before: State before action
        after: State after action
        context: Additional context (api_events, timeout, etc.)
        
    Returns:
        List of detected issues
    """
    issues = []
    
    try:
        # Run each assertion
        issue = await assert_meaningful_change(
            page, before, after, 
            context.get("timeout_ms", 3000)
        )
        if issue:
            issues.append(issue)
        
        issue = await assert_state_sync(
            page, before, after,
            context.get("api_events", [])
        )
        if issue:
            issues.append(issue)
        
        issue = await assert_routing(
            page, before, after,
            context.get("timeout_ms", 2000)
        )
        if issue:
            issues.append(issue)
        
        issue = await assert_form_validation(
            page,
            before.get("scan_id", ""),
            after.get("url", "")
        )
        if issue:
            issues.append(issue)
        
    except Exception as e:
        print(f"[Assertions] Error running assertions: {e}")
    
    return issues
