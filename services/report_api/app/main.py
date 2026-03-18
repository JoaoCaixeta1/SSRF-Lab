from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
import httpx

from app.settings import settings
from app.messaging import publish_audit_event
from app.ssrf_guard import validate_outbound_url, SSRFBlocked


class FetchRequest(BaseModel):
    url: HttpUrl


app = FastAPI(title="Report API (SSRF lab microservice)")


@app.get("/healthz")
def healthz():
    return {"status": "ok", "mode": settings.ssrf_mode}


@app.post("/fetch")
async def fetch(req: FetchRequest):
    url = str(req.url)

    publish_audit_event(
        {"event_type": "report.fetch.requested", "details": {"url": url}}
    )

    if settings.ssrf_mode.lower() == "fixed":
        allowed_hosts = {h.strip() for h in settings.ssrf_allowed_hosts.split(",") if h.strip()}
        try:
            validate_outbound_url(url, allowed_hosts=allowed_hosts)
        except SSRFBlocked as e:
            publish_audit_event(
                {"event_type": "report.fetch.blocked", "details": {"reason": str(e), "url": url}}
            )
            raise HTTPException(status_code=403, detail=f"SSRF blocked: {e}")

    timeout = httpx.Timeout(settings.http_timeout_seconds)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False, verify=False) as client:
        r = await client.get(url)

    content_type = r.headers.get("content-type", "")
    body_preview = r.text[:500]
    return {
        "status_code": r.status_code,
        "content_type": content_type,
        "preview": body_preview,
        "note": "In vulnerable mode this endpoint can be abused for SSRF.",
    }


@app.get("/")
def root():
    return {"message": "Report API is running", "mode": settings.ssrf_mode}

