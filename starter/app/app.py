import os

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

app = FastAPI()

WEBHOOK = os.environ["SLACK_WEBHOOK_URL"]
WARM_CACHE_MB = int(os.getenv("WARM_CACHE_MB", "200"))

# Stand-in for a warmed customer cache.
_cache = bytearray(b"\x01") * (WARM_CACHE_MB * 1024 * 1024)
_stats = {"invoices": 0, "rejected": 0}


class Invoice(BaseModel):
    customer: str
    amount: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    return {"status": "ready", "cache_mb": len(_cache) // (1024 * 1024)}


@app.get("/version")
def version():
    return {"release": os.getenv("RELEASE_ID", "unset")}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    return (
        "# TYPE invoicesvc_invoices_total counter\n"
        f"invoicesvc_invoices_total {_stats['invoices']}\n"
        "# TYPE invoicesvc_rejected_total counter\n"
        f"invoicesvc_rejected_total {_stats['rejected']}\n"
    )


@app.post("/invoice")
def invoice(body: Invoice):
    if body.amount <= 0:
        _stats["rejected"] += 1
        raise HTTPException(status_code=422, detail="amount must be positive")
    _stats["invoices"] += 1
    # Stub: the real service posts to the Slack webhook here.
    return {"notified": True, "customer": body.customer, "amount": body.amount}
