"""FastAPI webhook receiver for GitHub events."""
import hmac
import hashlib
import json
from fastapi import FastAPI, Request, HTTPException, Header
from storage import log_github_event
import asyncio

app = FastAPI(title="FocusBot Webhooks")

WEBHOOK_SECRET = "top_secret_change_me"  # override via GITHUB_WEBHOOK_SECRET env


def verify_signature(body: bytes, signature: str, secret: str) -> bool:
    if not signature:
        return False
    expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


@app.post("/webhook/github")
async def github_webhook(
    request: Request,
    x_hub_signature_256: str = Header(default=""),
    x_github_event: str = Header(default=""),
):
    body = await request.body()
    if not verify_signature(body, x_hub_signature_256, WEBHOOK_SECRET):
        raise HTTPException(status_code=401, detail="Invalid signature")

    payload = json.loads(body)
    repo = payload.get("repository", {}).get("full_name", "unknown/repo")

    # Only log events we care about
    if x_github_event in ("push", "pull_request"):
        await log_github_event(repo, x_github_event, payload)

    return {"status": "ok", "event": x_github_event, "repo": repo}


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
