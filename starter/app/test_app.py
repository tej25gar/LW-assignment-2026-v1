import os

os.environ.update(SLACK_WEBHOOK_URL="dummy", WARM_CACHE_MB="1")

from fastapi.testclient import TestClient  # noqa: E402

from app import app  # noqa: E402

client = TestClient(app)


def test_health():
    assert client.get("/health").status_code == 200


def test_invoice_rejects_bad_amount():
    r = client.post("/invoice", json={"customer": "acme", "amount": 0})
    assert r.status_code == 422
