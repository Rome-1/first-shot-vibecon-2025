"""
Action discovery and ranking for intelligent exploration.
Finds interactable elements, ranks by importance, and executes safely.
"""
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from playwright.async_api import Page, Locator
import re


@dataclass
class Action:
    """Represents a discovered action on a page"""
    selector: str
    label: str
    action_type: str  # click|fill|navigate
    role: Optional[str] = None
    rank: int = 0
    is_form: bool = False
    form_data: Optional[Dict[str, str]] = None
    is_visible: bool = True
    is_enabled: bool = True
    bounds: Optional[Dict[str, float]] = None


async def discover_actions(page: Page, max_actions: int = 50) -> List[Action]:
    """
    Discover all interactable elements on the page.
    
    Args:
        page: Playwright page instance
        max_actions: Maximum number of actions to return
        
    Returns:
        List of Action objects
    """
    try:
        actions = []
        
        # Query for interactable elements
        interactables = await page.evaluate("""
            () => {
                const elements = [];
                const selectors = [
                    '[role="button"]',
                    'button',
                    '[type="submit"]',
                    'a[href]',
                    '[role="tab"]',
                    '[role="menuitem"]',
                    '[data-testid]',
                    '[aria-controls]',
                    'input:not([type="hidden"])',
                    'textarea',
                    'select',
                    '[contenteditable="true"]'
                ];
                
                const seen = new Set();
                
                selectors.forEach(sel => {
                    document.querySelectorAll(sel).forEach(el => {
                        if (seen.has(el)) return;
                        seen.add(el);
                        
                        const style = window.getComputedStyle(el);
                        const rect = el.getBoundingClientRect();
                        const isVisible = style.display !== 'none' && 
                                        style.visibility !== 'hidden' &&
                                        rect.width > 0 && rect.height > 0;
                        
                        if (!isVisible) return;
                        
                        // Get label
                        let label = el.getAttribute('aria-label') ||
                                  el.getAttribute('title') ||
                                  el.getAttribute('data-testid') ||
                                  el.textContent?.trim() ||
                                  el.getAttribute('placeholder') ||
                                  el.getAttribute('name') ||
                                  '';
                        
                        // Truncate long labels
                        label = label.substring(0, 100).trim();
                        
                        // Build selector
                        let selector = '';
                        if (el.id) {
                            selector = `#${el.id}`;
                        } else if (el.getAttribute('data-testid')) {
                            selector = `[data-testid="${el.getAttribute('data-testid')}"]`;
                        } else if (el.name) {
                            selector = `[name="${el.name}"]`;
                        } else {
                            selector = el.tagName.toLowerCase();
                            if (el.className) {
                                const classes = el.className.split(' ').filter(c => c && !c.includes('active') && !c.includes('hover'));
                                if (classes.length > 0) {
                                    selector += '.' + classes.slice(0, 2).join('.');
                                }
                            }
                        }
                        
                        elements.push({
                            selector: selector,
                            label: label,
                            tag: el.tagName.toLowerCase(),
                            type: el.getAttribute('type'),
                            role: el.getAttribute('role'),
                            href: el.getAttribute('href'),
                            disabled: el.disabled || el.getAttribute('aria-disabled') === 'true',
                            bounds: {
                                top: rect.top,
                                left: rect.left,
                                width: rect.width,
                                height: rect.height
                            }
                        });
                    });
                });
                
                return elements;
            }
        """)
        
        # Convert to Action objects
        for el in interactables[:max_actions]:
            action_type = "click"
            if el["tag"] in ["input", "textarea", "select"]:
                action_type = "fill"
            elif el["tag"] == "a" and el.get("href"):
                action_type = "navigate"
            
            action = Action(
                selector=el["selector"],
                label=el["label"],
                action_type=action_type,
                role=el.get("role"),
                is_enabled=not el["disabled"],
                bounds=el.get("bounds")
            )
            
            actions.append(action)
        
        return actions
        
    except Exception as e:
        print(f"[Actions] Error discovering actions: {e}")
        return []


def rank_action(action: Action) -> int:
    """
    Rank an action by importance.
    
    Scoring:
    +5 for button/link/tab/menuitem roles
    +6 for CTA labels (Sign up, Login, Continue, etc.)
    +3 for primary/cta class names
    +2 for above-the-fold (top < 800)
    -10 if disabled
    -100 if fuzzy destructive (logout, delete, remove, purchase, checkout)
    
    Args:
        action: Action to rank
        
    Returns:
        Score (higher is better)
    """
    score = 0
    
    # Role bonus
    if action.role in ["button", "link", "tab", "menuitem"]:
        score += 5
    
    # Label analysis
    label_lower = action.label.lower()
    
    # CTA keywords
    cta_keywords = [
        "sign up", "signup", "log in", "login", "continue", "next",
        "add to cart", "checkout", "save", "submit", "search", "go",
        "get started", "start", "try", "demo", "learn more"
    ]
    if any(kw in label_lower for kw in cta_keywords):
        score += 6
    
    # Destructive keywords (penalty)
    destructive_keywords = [
        "logout", "log out", "sign out", "delete", "remove", "cancel",
        "purchase", "buy", "checkout", "pay", "confirm order", "place order",
        "remove account", "deactivate", "unsubscribe"
    ]
    if any(kw in label_lower for kw in destructive_keywords):
        score -= 100
    
    # Selector class analysis
    selector_lower = action.selector.lower()
    if re.search(r'(primary|cta|main|hero)', selector_lower):
        score += 3
    
    # Above the fold
    if action.bounds and action.bounds.get("top", 1000) < 800:
        score += 2
    
    # Disabled penalty
    if not action.is_enabled:
        score -= 10
    
    # Empty label penalty
    if not action.label or len(action.label) < 2:
        score -= 5
    
    return score


async def generate_form_data(page: Page, form_selector: str) -> Dict[str, str]:
    """
    Generate benign form data by inferring required fields.
    
    Args:
        page: Playwright page instance
        form_selector: CSS selector for the form
        
    Returns:
        Dictionary of field names to values
    """
    try:
        form_data = await page.evaluate(f"""
            (selector) => {{
                const form = document.querySelector(selector);
                if (!form) return {{}};
                
                const data = {{}};
                const inputs = form.querySelectorAll('input, textarea, select');
                
                inputs.forEach(input => {{
                    const name = input.name || input.id;
                    if (!name || input.type === 'hidden') return;
                    
                    const label = input.placeholder || 
                                input.getAttribute('aria-label') ||
                                document.querySelector(`label[for="${{input.id}}"]`)?.textContent || 
                                '';
                    
                    const labelLower = label.toLowerCase();
                    const nameLower = name.toLowerCase();
                    
                    // Generate value based on field type
                    if (input.type === 'email' || nameLower.includes('email') || labelLower.includes('email')) {{
                        data[name] = 'test@example.com';
                    }} else if (input.type === 'password' || nameLower.includes('password') || labelLower.includes('password')) {{
                        data[name] = 'TestPass123!';
                    }} else if (input.type === 'tel' || nameLower.includes('phone') || labelLower.includes('phone')) {{
                        data[name] = '555-0100';
                    }} else if (nameLower.includes('name') || labelLower.includes('name')) {{
                        if (labelLower.includes('first') || nameLower.includes('first')) {{
                            data[name] = 'John';
                        }} else if (labelLower.includes('last') || nameLower.includes('last')) {{
                            data[name] = 'Doe';
                        }} else {{
                            data[name] = 'John Doe';
                        }}
                    }} else if (input.type === 'url' || nameLower.includes('url') || nameLower.includes('website')) {{
                        data[name] = 'https://example.com';
                    }} else if (input.type === 'number' || input.type === 'range') {{
                        data[name] = '42';
                    }} else if (input.type === 'checkbox') {{
                        data[name] = 'true';
                    }} else if (input.tagName === 'SELECT') {{
                        const firstOption = input.querySelector('option:not([value=""])');
                        if (firstOption) {{
                            data[name] = firstOption.value;
                        }}
                    }} else {{
                        data[name] = 'Test input';
                    }}
                }});
                
                return data;
            }}
        """, form_selector)
        
        return form_data
        
    except Exception as e:
        print(f"[Actions] Error generating form data: {e}")
        return {}


async def execute_action(page: Page, action: Action, timeout_ms: int = 5000) -> Dict[str, Any]:
    """
    Safely execute an action with timeout.
    
    Args:
        page: Playwright page instance
        action: Action to execute
        timeout_ms: Timeout in milliseconds
        
    Returns:
        Dictionary with success status and details
    """
    try:
        result = {
            "success": False,
            "action": action.action_type,
            "selector": action.selector,
            "label": action.label,
            "error": None
        }
        
        # Locate element
        locator = page.locator(action.selector).first
        
        # Wait for element
        await locator.wait_for(state="visible", timeout=timeout_ms)
        
        # Execute based on type
        if action.action_type == "click":
            await locator.click(timeout=timeout_ms, force=False)
            result["success"] = True
            
        elif action.action_type == "fill" and action.form_data:
            for name, value in action.form_data.items():
                field = page.locator(f'[name="{name}"]').first
                await field.fill(value, timeout=timeout_ms)
            result["success"] = True
            
        elif action.action_type == "navigate":
            # Already handled by clicking
            pass
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "action": action.action_type,
            "selector": action.selector,
            "label": action.label,
            "error": str(e)
        }
