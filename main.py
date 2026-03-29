from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from gmail_service import fetch_code, fetch_link

app = FastAPI(title="Netflix Code Fetcher API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "message": "Netflix Code Fetcher API"}


@app.get("/api/latest-code")
def get_latest_code(type: str = Query(..., regex="^(household|signin)$")):
    success, message, code = fetch_code(type)
    return {"success": success, "message": message, "code": code}


@app.get("/api/latest-link")
def get_latest_link(type: str = Query(..., regex="^(household|reset)$")):
    success, message, link = fetch_link(type)
    return {"success": success, "message": message, "link": link}
