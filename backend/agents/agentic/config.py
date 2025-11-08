"""
Configuration reader for agentic features.
Centralized access to environment variables.
"""
import os


def get_agentic_enabled() -> bool:
    """Check if agentic features are enabled."""
    return os.getenv("AGENTIC_ENABLED", "false").lower() == "true"


def get_top_k_actions() -> int:
    """Get maximum number of actions to try per state."""
    return int(os.getenv("AGENTIC_TOP_K_ACTIONS", "5"))


def get_meaningful_change_timeout() -> int:
    """Get timeout in milliseconds for meaningful change detection."""
    return int(os.getenv("AGENTIC_MEANINGFUL_CHANGE_TIMEOUT_MS", "3000"))


def get_config() -> dict:
    """Get all agentic configuration as a dictionary."""
    return {
        "enabled": get_agentic_enabled(),
        "top_k_actions": get_top_k_actions(),
        "meaningful_change_timeout_ms": get_meaningful_change_timeout()
    }
