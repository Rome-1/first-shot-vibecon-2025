"""
Lightweight planner with priority queue for intelligent exploration.
Ranks states by novelty, goal alignment, and penalty scores.
"""
import heapq
from dataclasses import dataclass, field
from typing import Dict, Any, List, Set, Optional
from agents.agentic.actions import Action
import re


@dataclass(order=True)
class StateScore:
    """Priority queue item with state and score"""
    priority: float
    state_id: str = field(compare=False)
    url: str = field(compare=False)
    depth: int = field(compare=False)
    actions: List[Action] = field(default_factory=list, compare=False)
    metadata: Dict[str, Any] = field(default_factory=dict, compare=False)


class Planner:
    """
    Priority queue planner for state exploration.
    Uses beam search with scoring based on novelty and goal alignment.
    """
    
    def __init__(self, max_queue_size: int = 100):
        self.queue: List[StateScore] = []
        self.visited_states: Set[str] = set()
        self.action_history: Dict[str, int] = {}  # selector -> count
        self.max_queue_size = max_queue_size
    
    def push_state(
        self,
        state_id: str,
        url: str,
        depth: int,
        actions: List[Action],
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Add a state to the priority queue.
        
        Args:
            state_id: Unique state identifier
            url: Page URL
            depth: Current exploration depth
            actions: Available actions from this state
            metadata: Additional state information
        """
        try:
            # Skip if already visited
            if state_id in self.visited_states:
                return
            
            # Compute priority
            priority = self._compute_priority(state_id, url, actions, metadata or {})
            
            # Add to queue (negative priority for max heap behavior)
            item = StateScore(
                priority=-priority,  # Negate for max heap
                state_id=state_id,
                url=url,
                depth=depth,
                actions=actions,
                metadata=metadata or {}
            )
            
            heapq.heappush(self.queue, item)
            
            # Trim queue if too large
            if len(self.queue) > self.max_queue_size:
                self.queue = heapq.nsmallest(self.max_queue_size, self.queue)
                heapq.heapify(self.queue)
            
        except Exception as e:
            print(f"[Planner] Error pushing state: {e}")
    
    def pop_best_state(self) -> Optional[StateScore]:
        """
        Pop the highest priority state from the queue.
        
        Returns:
            StateScore or None if queue is empty
        """
        try:
            if not self.queue:
                return None
            
            item = heapq.heappop(self.queue)
            self.visited_states.add(item.state_id)
            
            return item
            
        except Exception as e:
            print(f"[Planner] Error popping state: {e}")
            return None
    
    def is_empty(self) -> bool:
        """Check if the queue is empty"""
        return len(self.queue) == 0
    
    def record_action(self, selector: str) -> None:
        """Record that an action was executed (for penalty calculation)"""
        self.action_history[selector] = self.action_history.get(selector, 0) + 1
    
    def _compute_priority(
        self,
        state_id: str,
        url: str,
        actions: List[Action],
        metadata: Dict[str, Any]
    ) -> float:
        """
        Compute priority score for a state.
        
        Score = novelty + goal_alignment - penalty
        
        Args:
            state_id: State identifier
            url: Page URL
            actions: Available actions
            metadata: State metadata
            
        Returns:
            Priority score (higher is better)
        """
        score = 0.0
        
        # Novelty score (unseen state = high priority)
        if state_id not in self.visited_states:
            score += 10.0
        
        # Content delta (from metadata if available)
        if metadata.get("phash_delta", 0) > 0.3:
            score += 5.0
        
        # URL depth (prefer shallower pages slightly)
        url_depth = url.count('/') - 2  # Subtract protocol://
        score -= url_depth * 0.5
        
        # Goal alignment (high-value actions)
        if actions:
            max_action_score = max((self._goal_alignment_score(a) for a in actions), default=0)
            score += max_action_score
        
        # Penalty for repeated actions
        penalty = sum(
            self.action_history.get(a.selector, 0) * 2
            for a in actions
        )
        score -= penalty
        
        # Menu explosion penalty (too many similar actions)
        if len(actions) > 20:
            score -= 5.0
        
        return score
    
    def _goal_alignment_score(self, action: Action) -> float:
        """
        Score an action based on goal alignment.
        Prefers navigation-relevant actions over generic ones.
        
        Args:
            action: Action to score
            
        Returns:
            Goal alignment score
        """
        score = 0.0
        label_lower = action.label.lower()
        
        # High-value navigation keywords
        nav_keywords = [
            "product", "service", "feature", "about", "pricing",
            "demo", "docs", "documentation", "api", "tutorial",
            "example", "showcase", "portfolio", "blog", "news"
        ]
        
        for keyword in nav_keywords:
            if keyword in label_lower:
                score += 3.0
                break
        
        # CTA keywords
        cta_keywords = [
            "sign up", "get started", "try", "demo", "contact",
            "download", "learn more", "explore"
        ]
        
        for keyword in cta_keywords:
            if keyword in label_lower:
                score += 4.0
                break
        
        # Avoid utility/footer links
        utility_keywords = [
            "privacy", "terms", "cookie", "legal", "copyright",
            "facebook", "twitter", "linkedin", "instagram"
        ]
        
        for keyword in utility_keywords:
            if keyword in label_lower:
                score -= 2.0
                break
        
        return score
    
    def get_stats(self) -> Dict[str, Any]:
        """Get planner statistics"""
        return {
            "queue_size": len(self.queue),
            "visited_states": len(self.visited_states),
            "actions_executed": sum(self.action_history.values()),
            "unique_actions": len(self.action_history)
        }


def novelty_score(state: Dict[str, Any], visited_states: Set[str]) -> float:
    """
    Compute novelty score for a state.
    
    Args:
        state: State dictionary
        visited_states: Set of visited state IDs
        
    Returns:
        Novelty score (0-1, higher is more novel)
    """
    state_id = state.get("state_id", "")
    
    # Unseen state is fully novel
    if state_id not in visited_states:
        return 1.0
    
    # Seen state has no novelty
    return 0.0


def penalty_score(action: Action, history: Dict[str, int]) -> float:
    """
    Compute penalty for an action based on history.
    
    Args:
        action: Action to evaluate
        history: Dictionary of selector -> execution count
        
    Returns:
        Penalty score (0-1, higher is worse)
    """
    count = history.get(action.selector, 0)
    
    # Penalize repeated actions
    if count == 0:
        return 0.0
    elif count == 1:
        return 0.3
    elif count == 2:
        return 0.6
    else:
        return 1.0
