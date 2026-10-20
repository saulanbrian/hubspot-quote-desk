from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class QuoteRequest(BaseModel):
    request_id: str
    text: str
    attachment_text: str | None = None
    sender_email: str


@app.post("/quote-drafts")
def quote_drafts(req: QuoteRequest):
    return {
        "run_id": "stub-001",
        "status": "done",
        "lines": [
            {
                "request": "mesh office chairs",
                "qty": 20,
                "match_sku": "SKU-114",
                "match_name": "ErgoMesh Chair Black",
                "match_score": 0.91,
                "unit_price": 3200,
                "line_total": 57600,
                "flags": [],
            }
        ],
        "summary": "Office chairs are needed and a match is found: SKU-114 with enough quantity to satisfy order",
        "total": 57600,
        "needs_review": False,
        "review_reasons": [],
    }
