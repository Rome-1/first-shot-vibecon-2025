import os
from motor.motor_asyncio import AsyncIOMotorClient
from typing import List, Optional, Dict, Any
from models import Scan, PageVisit, Issue


class Database:
    def __init__(self):
        mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
        self.client = AsyncIOMotorClient(mongo_url)
        self.db_name = "bugscout"
        self.db = self.client[self.db_name]
        self.scans = self.db["scans"]
        self.page_visits = self.db["page_visits"]
        self.issues = self.db["issues"]
        # Agentic collections (additive)
        self.state_nodes = self.db["state_nodes"]
        self.event_edges = self.db["event_edges"]

    async def init_indexes(self):
        """Create indexes for performance"""
        await self.scans.create_index([("created_at", -1)])
        await self.page_visits.create_index([("scan_id", 1)])
        await self.issues.create_index([("scan_id", 1)])
        await self.issues.create_index([("category", 1)])
        await self.issues.create_index([("severity", 1)])
        
        # Agentic indexes (additive)
        await self.state_nodes.create_index([("scan_id", 1)])
        await self.state_nodes.create_index([("discovered_at", -1)])
        await self.event_edges.create_index([("scan_id", 1)])
        await self.event_edges.create_index([("timestamp", 1)])
        await self.event_edges.create_index([("scan_id", 1), ("timestamp", 1)])

    async def create_scan(self, scan: Scan) -> str:
        await self.scans.insert_one(scan.model_dump())
        return scan.id

    async def get_scan(self, scan_id: str) -> Optional[Scan]:
        data = await self.scans.find_one({"id": scan_id})
        return Scan(**data) if data else None

    async def update_scan(self, scan_id: str, updates: Dict[str, Any]):
        await self.scans.update_one({"id": scan_id}, {"$set": updates})

    async def get_recent_scans(self, limit: int = 10) -> List[Scan]:
        cursor = self.scans.find().sort("created_at", -1).limit(limit)
        return [Scan(**doc) async for doc in cursor]

    async def create_page_visit(self, page_visit: PageVisit):
        await self.page_visits.insert_one(page_visit.model_dump())

    async def get_page_visits(self, scan_id: str, skip: int = 0, limit: int = 50) -> List[PageVisit]:
        cursor = self.page_visits.find({"scan_id": scan_id}).skip(skip).limit(limit)
        return [PageVisit(**doc) async for doc in cursor]

    async def create_issue(self, issue: Issue):
        await self.issues.insert_one(issue.model_dump())

    async def get_issues(
        self,
        scan_id: str,
        category: Optional[str] = None,
        severity: Optional[str] = None,
        query: Optional[str] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> List[Issue]:
        filters = {"scan_id": scan_id}
        if category:
            filters["category"] = category
        if severity:
            filters["severity"] = severity
        if query:
            filters["$or"] = [
                {"title": {"$regex": query, "$options": "i"}},
                {"description": {"$regex": query, "$options": "i"}},
            ]
        cursor = self.issues.find(filters).sort("ts", -1).skip(skip).limit(limit)
        return [Issue(**doc) async for doc in cursor]

    async def count_issues(self, scan_id: str) -> int:
        return await self.issues.count_documents({"scan_id": scan_id})


db = Database()
