import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from gmail_service import email_fetcher

app = FastAPI(title="Netflix Code Fetcher API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/status")
def status():
    return {
        "status": "ok",
        "gmail_connected": email_fetcher.is_ready()
    }


@app.get("/api/household-code")
def get_household_code(email: str = Query(..., description="Netflix account email")):
    code, link, timestamp = email_fetcher.fetch_household_code(email, limit=30)
    if code:
        return {"success": True, "type": "code", "value": code, "timestamp": timestamp}
    if link:
        return {"success": True, "type": "link", "value": link, "timestamp": timestamp}
    return {"success": False, "type": None, "value": None, "timestamp": None,
            "message": "No household code or link found. Make sure the email has been sent."}


@app.get("/api/signin-code")
def get_signin_code(email: str = Query(..., description="Netflix account email")):
    code, timestamp = email_fetcher.fetch_signin_code(email, limit=30)
    if code:
        return {"success": True, "type": "code", "value": code, "timestamp": timestamp}
    return {"success": False, "type": None, "value": None, "timestamp": None,
            "message": "No sign-in code found. Make sure the email has been sent."}


@app.get("/api/household-link")
def get_household_link(email: str = Query(..., description="Netflix account email")):
    code, link, timestamp = email_fetcher.fetch_household_code(email, limit=30)
    if link:
        return {"success": True, "type": "link", "value": link, "timestamp": timestamp}
    return {"success": False, "type": None, "value": None, "timestamp": None,
            "message": "No household link found. Make sure the email has been sent."}


@app.get("/api/reset-link")
def get_reset_link(email: str = Query(..., description="Netflix account email")):
    link, timestamp = email_fetcher.fetch_reset_link(email, limit=30)
    if link:
        return {"success": True, "type": "link", "value": link, "timestamp": timestamp}
    return {"success": False, "type": None, "value": None, "timestamp": None,
            "message": "No password reset link found. Make sure the email has been sent."}


frontend_dist = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web_frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    @app.get("/", include_in_schema=False)
    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str = ""):
        index = os.path.join(frontend_dist, "index.html")
        if os.path.exists(index):
            return FileResponse(index)
        raise HTTPException(status_code=404, detail="Frontend not built yet")
