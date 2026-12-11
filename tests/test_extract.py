from fastapi.testclient import TestClient

from main import ExtractionError, Invoice, app

client = TestClient(app)


async def fake_extract(text, metrics=None):
    return Invoice(
        vendor="Test Company",
        date="2026-12-10",
        total="1000",
        items=[
            {
                "name": "Laptop",
                "quantity": 2,
                "price": "500",
            }
        ],
    )


def test_extract_success(monkeypatch):
    monkeypatch.setattr("main.extract_invoice_async", fake_extract)

    response = client.post(
        "/extract",
        json={"text": "Invoice Number: INV-101. Vendor: Test Company."},
    )

    assert response.status_code == 200
    assert response.json()["vendor"] == "Test Company"
    assert response.json()["total"] == "1000"
    assert response.json()["items"][0]["name"] == "Laptop"


def test_extract_short_text():
    response = client.post(
        "/extract",
        json={"text": "Short"},
    )

    assert response.status_code == 422


async def fake_extract_error(text, metrics=None):
    raise ExtractionError("Simulated LLM failure.")


def test_extract_llm_failure(monkeypatch):
    monkeypatch.setattr("main.extract_invoice_async", fake_extract_error)

    response = client.post(
        "/extract",
        json={"text": "Invoice Number: INV-101. Vendor: Test Company."},
    )

    assert response.status_code == 502
    assert response.json()["detail"] == "Invoice extraction failed."


def test_extract_empty_body():
    response = client.post("/extract", json={})

    assert response.status_code == 422
