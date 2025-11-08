from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import uuid


class ScanInput(BaseModel):
    url: str
    same_origin_only: bool = True
    respect_robots: bool = True
    max_depth: int = 2
    max_pages: int = 30
    device: str = "desktop"  # desktop|mobile
    max_runtime_sec: int = 180
    watch_mode: bool = False
    auth: Optional[Dict[str, str]] = None


class ScanStats(BaseModel):
    pages_visited: int = 0
    issues_found: int = 0
    duration_ms: int = 0
    # Agentic stats (additive)
    states_discovered: int = 0
    actions_executed: int = 0
    flows_attempted: int = 0
    flows_completed: int = 0


class Scan(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "queued"  # queued|running|done|error|canceled
    input: ScanInput
    stats: ScanStats = Field(default_factory=ScanStats)
    error: Optional[str] = None


class ConsoleEntry(BaseModel):
    type: str  # log|warn|error
    msg: str


class RequestEntry(BaseModel):
    url: str
    status: Optional[int] = None
    failed: bool = False


class PageVisit(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str
    url: str
    status_code: Optional[int] = None
    duration_ms: Optional[int] = None
    console: List[ConsoleEntry] = Field(default_factory=list)
    requests: List[RequestEntry] = Field(default_factory=list)
    screenshot_path: Optional[str] = None
    ts: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class IssueEvidence(BaseModel):
    screenshot_path: Optional[str] = None
    console_excerpt: Optional[str] = None
    request_url: Optional[str] = None
    rule_id: Optional[str] = None


class Issue(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scan_id: str
    page_url: str
    category: str  # http|console|resource|js|layout|accessibility|performance|other|noop|state_desync|stale_render|missing_validation
    severity: str  # low|medium|high|critical
    title: str
    description: str
    selector: Optional[str] = None
    repro_steps: List[str] = Field(default_factory=list)
    evidence: IssueEvidence = Field(default_factory=IssueEvidence)
    metadata: Optional[Dict[str, Any]] = None
    ts: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# Agentic models (additive)
class StateNode(BaseModel):
    state_id: str
    scan_id: str
    url: str
    canonical_url: str
    title: str
    phash: str
    text_hash: str
    role_histogram: Dict[str, int] = Field(default_factory=dict)
    discovered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class EventEdge(BaseModel):
    scan_id: str
    from_state: str
    to_state: str
    action_type: str  # click|fill|navigate
    action_label: Optional[str] = None
    action_selector: Optional[str] = None
    success: bool = True
    screenshot_path: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

