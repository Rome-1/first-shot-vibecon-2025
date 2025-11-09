import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse, HTMLResponse
from sse_starlette.sse import EventSourceResponse
from typing import Optional, List
import json

from models import Scan, ScanInput, PageVisit, Issue
from database import db
from scanner import ScanRunner

# Track running scanners for cancellation
running_scanners = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db.init_indexes()
    yield
    # Shutdown
    pass


app = FastAPI(lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Background task to run scan
async def run_scan_task(scan: Scan):
    runner = ScanRunner(scan)
    running_scanners[scan.id] = runner
    try:
        await runner.run()
    except Exception as e:
        # Log the full error for debugging
        import traceback
        error_msg = f"Scan failed: {str(e)}"
        print(f"[ERROR] {error_msg}")
        print(traceback.format_exc())
        # Error already handled in runner.run(), just ensure cleanup
    finally:
        running_scanners.pop(scan.id, None)


@app.post("/api/scans")
async def create_scan(scan_input: ScanInput, background_tasks: BackgroundTasks):
    """Create and start a new scan"""
    scan = Scan(input=scan_input)
    await db.create_scan(scan)
    
    # Start scan in background
    background_tasks.add_task(run_scan_task, scan)
    
    return {"scan_id": scan.id}


@app.get("/api/scans/{scan_id}")
async def get_scan(scan_id: str):
    """Get scan summary"""
    scan = await db.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan


@app.get("/api/scans")
async def list_scans(limit: int = Query(default=10, le=100)):
    """List recent scans"""
    scans = await db.get_recent_scans(limit=limit)
    return {"scans": scans}


@app.get("/api/scans/{scan_id}/stream")
async def stream_scan(scan_id: str):
    """SSE stream of scan events"""
    scan = await db.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    async def event_generator():
        runner = running_scanners.get(scan_id)
        if not runner:
            # Scan already finished or not started
            scan = await db.get_scan(scan_id)
            yield {"event": "finished" if scan.status == "done" else scan.status, "data": json.dumps({"status": scan.status})}
            return
        
        # Stream events from the runner
        while True:
            try:
                event = await asyncio.wait_for(runner.event_queue.get(), timeout=1.0)
                yield {"event": event["type"], "data": json.dumps(event["data"])}
                
                if event["type"] in ["finished", "error"]:
                    break
            except asyncio.TimeoutError:
                # Send keepalive
                yield {"event": "keepalive", "data": json.dumps({})}
                
                # Check if scan is still running
                if scan_id not in running_scanners:
                    break
    
    return EventSourceResponse(event_generator())


@app.get("/api/scans/{scan_id}/issues")
async def get_scan_issues(
    scan_id: str,
    category: Optional[str] = None,
    severity: Optional[str] = None,
    q: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, le=200),
):
    """Get issues for a scan with filtering"""
    skip = (page - 1) * limit
    issues = await db.get_issues(
        scan_id=scan_id,
        category=category,
        severity=severity,
        query=q,
        skip=skip,
        limit=limit,
    )
    total = await db.count_issues(scan_id)
    return {
        "issues": issues,
        "page": page,
        "limit": limit,
        "total": total,
    }


@app.get("/api/scans/{scan_id}/pages")
async def get_scan_pages(
    scan_id: str,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, le=200),
):
    """Get page visits for a scan"""
    skip = (page - 1) * limit
    pages = await db.get_page_visits(scan_id, skip=skip, limit=limit)
    return {
        "pages": pages,
        "page": page,
        "limit": limit,
    }


@app.get("/api/scans/{scan_id}/screenshots/{filename}")
async def get_screenshot(scan_id: str, filename: str):
    """Serve screenshot images"""
    # Validate filename to prevent directory traversal
    if "/" in filename or ".." in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    screenshot_path = f"/app/storage/{scan_id}/pages/{filename}"
    if not os.path.exists(screenshot_path):
        raise HTTPException(status_code=404, detail="Screenshot not found")
    
    return FileResponse(screenshot_path, media_type="image/png")


@app.get("/api/scans/{scan_id}/report.json")
async def get_scan_report_json(scan_id: str):
    """Download scan report as JSON"""
    report_path = f"/app/storage/{scan_id}/report.json"
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(report_path, media_type="application/json", filename=f"bugscout-{scan_id}.json")


@app.get("/api/scans/{scan_id}/report.zip")
async def get_scan_report_zip(scan_id: str):
    """Download scan report as ZIP"""
    report_path = f"/app/storage/{scan_id}/report.zip"
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(report_path, media_type="application/zip", filename=f"bugscout-{scan_id}.zip")


@app.get("/api/scans/{scan_id}/flows")
async def get_scan_flows(scan_id: str, limit: int = 100):
    """Get event flow graph for a scan (agentic feature)"""
    try:
        # Import here to avoid circular dependency
        from agents.agentic.graph import get_edges_for_scan
        
        edges = await get_edges_for_scan(scan_id, limit)
        
        return {
            "scan_id": scan_id,
            "edges": [{
                "from_state": edge.get("from_state", ""),
                "to_state": edge.get("to_state", ""),
                "action_type": edge.get("action_type", ""),
                "action_label": edge.get("action_label", ""),
                "action_selector": edge.get("action_selector", ""),
                "success": edge.get("success", True),
                "screenshot_path": edge.get("screenshot_path", ""),
                "timestamp": edge.get("timestamp", "").isoformat() if edge.get("timestamp") else ""
            } for edge in edges]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching flows: {str(e)}")


@app.post("/api/scans/{scan_id}/cancel")
async def cancel_scan(scan_id: str):
    """Cancel a running scan"""
    runner = running_scanners.get(scan_id)
    if not runner:
        raise HTTPException(status_code=404, detail="Scan not running")
    
    await runner.cancel()
    await db.update_scan(scan_id, {"status": "canceled"})
    return {"status": "canceled"}


@app.get("/api/healthz")
async def health_check():
    return {"status": "ok"}


# Test site endpoints
@app.get("/api/testsite/broken-image")
async def testsite_broken_image():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>Test: Broken Image</title></head>
    <body>
        <h1>Broken Image Test</h1>
        <img src="/nonexistent-image.png" alt="This image will fail to load">
        <p>This page has a broken image.</p>
    </body>
    </html>
    """)


@app.get("/api/testsite/broken-link")
async def testsite_broken_link():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>Test: Broken Link</title></head>
    <body>
        <h1>Broken Link Test</h1>
        <a href="/api/testsite/nonexistent-page">This link is broken</a>
        <p>This page has a broken link.</p>
    </body>
    </html>
    """)


@app.get("/api/testsite/console-error")
async def testsite_console_error():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>Test: Console Error</title></head>
    <body>
        <h1>Console Error Test</h1>
        <p>This page throws a console error.</p>
        <script>
            console.error('Intentional test error');
            throw new Error('Test error - this is intentional');
        </script>
    </body>
    </html>
    """)


@app.get("/api/testsite/a11y-violations")
async def testsite_a11y():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>Test: Accessibility</title></head>
    <body>
        <h1>Accessibility Test</h1>
        <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='100' height='100'%3E%3Crect fill='%23ccc' width='100' height='100'/%3E%3C/svg%3E">
        <button style="background: #eee; color: #ddd;">Low Contrast Button</button>
    </body>
    </html>
    """)


@app.get("/api/testsite")
async def testsite_home():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>BugScout Test Site</title></head>
    <body style="font-family: sans-serif; max-width: 800px; margin: 50px auto; padding: 20px;">
        <h1>BugScout Test Site</h1>
        <p>This test site contains intentional bugs for BugScout to find.</p>
        <ul>
            <li><a href="/api/testsite/broken-image">Broken Image Test</a></li>
            <li><a href="/api/testsite/broken-link">Broken Link Test</a></li>
            <li><a href="/api/testsite/console-error">Console Error Test</a></li>
            <li><a href="/api/testsite/a11y-violations">Accessibility Test</a></li>
        </ul>
    </body>
    </html>
    """)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
