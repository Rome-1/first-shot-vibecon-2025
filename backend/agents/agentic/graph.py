"""
Event graph persistence for state nodes and transitions.
Non-blocking writes to MongoDB for state exploration tracking.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
from database import db


async def save_state(scan_id: str, node: Dict[str, Any]) -> None:
    """
    Save a state node to the graph (non-blocking, ignore duplicates).
    
    Args:
        scan_id: ID of the scan
        node: State node data (must include state_id)
    """
    try:
        node_doc = {
            "_id": node["state_id"],  # Use state_id as primary key
            "scan_id": scan_id,
            "url": node.get("url", ""),
            "canonical_url": node.get("canonical_url", ""),
            "title": node.get("title", ""),
            "phash": node.get("phash", ""),
            "text_hash": node.get("text_hash", ""),
            "role_histogram": node.get("role_histogram", {}),
            "discovered_at": datetime.now(timezone.utc)
        }
        
        # Insert, ignore duplicate key errors
        await db.client[db.db_name].state_nodes.insert_one(node_doc)
        
    except Exception as e:
        # Silently ignore duplicate key errors
        if "duplicate key error" not in str(e).lower():
            print(f"[Graph] Error saving state: {e}")


async def save_edge(scan_id: str, edge: Dict[str, Any]) -> None:
    """
    Save an event edge (transition) to the graph.
    
    Args:
        scan_id: ID of the scan
        edge: Edge data with from_state, to_state, action, timestamp
    """
    try:
        edge_doc = {
            "scan_id": scan_id,
            "from_state": edge.get("from_state", ""),
            "to_state": edge.get("to_state", ""),
            "action_type": edge.get("action_type", ""),
            "action_label": edge.get("action_label", ""),
            "action_selector": edge.get("action_selector", ""),
            "success": edge.get("success", True),
            "screenshot_path": edge.get("screenshot_path", ""),
            "timestamp": edge.get("timestamp", datetime.now(timezone.utc))
        }
        
        await db.client[db.db_name].event_edges.insert_one(edge_doc)
        
    except Exception as e:
        print(f"[Graph] Error saving edge: {e}")


async def get_state_by_id(state_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve a state node by its ID.
    
    Args:
        state_id: State identifier
        
    Returns:
        State node dict or None if not found
    """
    try:
        node = await db.client[db.db_name].state_nodes.find_one({"_id": state_id})
        return node
    except Exception as e:
        print(f"[Graph] Error getting state: {e}")
        return None


async def get_edges_for_scan(scan_id: str, limit: int = 1000) -> List[Dict[str, Any]]:
    """
    Get all event edges for a scan (for UI display).
    
    Args:
        scan_id: ID of the scan
        limit: Maximum number of edges to return
        
    Returns:
        List of edge documents
    """
    try:
        cursor = db.client[db.db_name].event_edges.find(
            {"scan_id": scan_id}
        ).sort("timestamp", 1).limit(limit)
        
        edges = []
        async for doc in cursor:
            edges.append(doc)
        return edges
        
    except Exception as e:
        print(f"[Graph] Error getting edges: {e}")
        return []


async def get_state_count(scan_id: str) -> int:
    """
    Count unique states discovered in a scan.
    
    Args:
        scan_id: ID of the scan
        
    Returns:
        Number of unique states
    """
    try:
        count = await db.client[db.db_name].state_nodes.count_documents({"scan_id": scan_id})
        return count
    except Exception as e:
        print(f"[Graph] Error counting states: {e}")
        return 0


async def init_graph_indexes() -> None:
    """
    Create indexes for graph collections (called once at startup).
    """
    try:
        # Index on state_nodes
        await db.client[db.db_name].state_nodes.create_index("scan_id")
        await db.client[db.db_name].state_nodes.create_index("discovered_at")
        
        # Index on event_edges
        await db.client[db.db_name].event_edges.create_index("scan_id")
        await db.client[db.db_name].event_edges.create_index("timestamp")
        await db.client[db.db_name].event_edges.create_index([("scan_id", 1), ("timestamp", 1)])
        
        print("[Graph] Indexes created successfully")
        
    except Exception as e:
        print(f"[Graph] Error creating indexes: {e}")
