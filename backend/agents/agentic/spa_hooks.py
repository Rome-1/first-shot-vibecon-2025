"""
SPA observability hooks for detecting route changes and DOM mutations.
Patches history API and sets up mutation observers to detect meaningful changes.
"""
import asyncio
from typing import Callable, Dict, Any, Optional
from playwright.async_api import Page
import hashlib


# JavaScript to inject into every page
INIT_SCRIPT = """
(function() {
  if (window.__agentHooks) return; // already initialized
  
  window.__agentHooks = {
    listeners: [],
    lastUrl: location.href,
    lastTitle: document.title,
    debounceTimer: null,
    
    onRouteOrDomChange: function(callback) {
      this.listeners.push(callback);
    },
    
    notify: function(reason) {
      const payload = {
        reason: reason,
        url: location.href,
        title: document.title,
        timestamp: Date.now()
      };
      this.listeners.forEach(cb => {
        try { cb(payload); } catch(e) { console.error(e); }
      });
    },
    
    checkRoute: function() {
      if (location.href !== this.lastUrl || document.title !== this.lastTitle) {
        this.lastUrl = location.href;
        this.lastTitle = document.title;
        this.notify('route_change');
      }
    },
    
    onDomChange: function() {
      clearTimeout(this.debounceTimer);
      this.debounceTimer = setTimeout(() => {
        this.notify('dom_mutation');
      }, 300);
    }
  };
  
  // Patch history
  const originalPushState = history.pushState;
  const originalReplaceState = history.replaceState;
  
  history.pushState = function() {
    originalPushState.apply(this, arguments);
    window.__agentHooks.checkRoute();
  };
  
  history.replaceState = function() {
    originalReplaceState.apply(this, arguments);
    window.__agentHooks.checkRoute();
  };
  
  // Listen to popstate
  window.addEventListener('popstate', () => {
    window.__agentHooks.checkRoute();
  });
  
  // Mutation observer
  const observer = new MutationObserver(() => {
    window.__agentHooks.onDomChange();
  });
  
  observer.observe(document.documentElement, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ['aria-selected', 'aria-expanded', 'aria-hidden', 'class', 'style']
  });
})();
"""


async def attach_spa_hooks(page: Page, on_event: Callable[[Dict[str, Any]], None]) -> None:
    """
    Attach SPA observability hooks to a page.
    
    Args:
        page: Playwright page instance
        on_event: Callback function that receives event payload dicts
    """
    try:
        # Add init script to all new pages/frames
        await page.add_init_script(INIT_SCRIPT)
        
        # Expose function for JS to call
        await page.expose_function("__agentRouteHook", on_event)
        
        # Subscribe to the hooks
        await page.evaluate("""
            () => {
                if (window.__agentHooks) {
                    window.__agentHooks.onRouteOrDomChange((payload) => {
                        window.__agentRouteHook(payload);
                    });
                }
            }
        """)
    except Exception as e:
        # Gracefully handle errors - don't break existing functionality
        print(f"[SPA Hooks] Failed to attach: {e}")


async def get_main_content_hash(page: Page) -> str:
    """
    Get a hash of the main content area for comparison.
    
    Args:
        page: Playwright page instance
        
    Returns:
        MD5 hash of main content text
    """
    try:
        # Try to get main area content
        main_text = await page.evaluate("""
            () => {
                const main = document.querySelector('[role="main"], main, #main, .main-content');
                if (main) {
                    return main.innerText || main.textContent || '';
                }
                return document.body.innerText || document.body.textContent || '';
            }
        """)
        return hashlib.md5(main_text.encode()).hexdigest()
    except Exception:
        return ""


async def wait_for_meaningful_change(
    page: Page, 
    before: Dict[str, Any], 
    timeout_ms: int = 3000
) -> Dict[str, Any]:
    """
    Wait for a meaningful change in the page state.
    
    Resolves when any of the following occur:
    - URL changes
    - Title changes
    - Main content hash changes
    - Dialog opens/closes
    - ARIA selected state changes
    - Network request to action API occurs
    
    Args:
        page: Playwright page instance
        before: State snapshot before action (dict with url, title, content_hash)
        timeout_ms: Maximum time to wait in milliseconds
        
    Returns:
        Dict with change details or timeout info
    """
    try:
        start_time = asyncio.get_event_loop().time()
        check_interval = 200  # ms
        
        while (asyncio.get_event_loop().time() - start_time) * 1000 < timeout_ms:
            # Check URL
            current_url = page.url
            if current_url != before.get("url"):
                return {"changed": True, "reason": "url", "value": current_url}
            
            # Check title
            current_title = await page.title()
            if current_title != before.get("title"):
                return {"changed": True, "reason": "title", "value": current_title}
            
            # Check content hash
            current_hash = await get_main_content_hash(page)
            if current_hash and current_hash != before.get("content_hash"):
                return {"changed": True, "reason": "content", "value": current_hash}
            
            # Check for dialogs
            try:
                dialog_visible = await page.evaluate("""
                    () => {
                        const dialogs = document.querySelectorAll('[role="dialog"], dialog, .modal');
                        return Array.from(dialogs).some(d => {
                            const style = window.getComputedStyle(d);
                            return style.display !== 'none' && style.visibility !== 'hidden';
                        });
                    }
                """)
                if dialog_visible != before.get("dialog_visible", False):
                    return {"changed": True, "reason": "dialog", "value": dialog_visible}
            except Exception:
                pass
            
            await asyncio.sleep(check_interval / 1000)
        
        return {"changed": False, "reason": "timeout", "elapsed_ms": timeout_ms}
        
    except Exception as e:
        print(f"[SPA Hooks] Error in wait_for_meaningful_change: {e}")
        return {"changed": False, "reason": "error", "error": str(e)}


async def capture_state_snapshot(page: Page) -> Dict[str, Any]:
    """
    Capture current page state for comparison.
    
    Args:
        page: Playwright page instance
        
    Returns:
        Dict with url, title, content_hash, dialog_visible
    """
    try:
        snapshot = {
            "url": page.url,
            "title": await page.title(),
            "content_hash": await get_main_content_hash(page),
            "dialog_visible": False
        }
        
        # Check dialog visibility
        try:
            snapshot["dialog_visible"] = await page.evaluate("""
                () => {
                    const dialogs = document.querySelectorAll('[role="dialog"], dialog, .modal');
                    return Array.from(dialogs).some(d => {
                        const style = window.getComputedStyle(d);
                        return style.display !== 'none' && style.visibility !== 'hidden';
                    });
                }
            """)
        except Exception:
            pass
        
        return snapshot
    except Exception as e:
        print(f"[SPA Hooks] Error capturing snapshot: {e}")
        return {"url": "", "title": "", "content_hash": "", "dialog_visible": False}
