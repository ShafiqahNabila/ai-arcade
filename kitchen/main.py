import os

os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
os.environ.setdefault("OTEL_SDK_DISABLED", "true")

from fastapi import Depends, FastAPI  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

import jobs  # noqa: E402
from arcade import from_gateway, request_id  # noqa: E402

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class CookBody(BaseModel):
    ingredients: list[str] | str = Field(default_factory=list)
    allergies: list[str] | str = Field(default_factory=list)
    servings: int = Field(default=2, ge=1, le=8)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/orders")
def new_order(player=Depends(from_gateway)):
    return jobs.new_order(player)


@app.get("/orders/{order_id}")
def get_order(order_id: str, player=Depends(from_gateway)):
    return jobs.view(order_id, player)


@app.post("/orders/{order_id}/cook")
def cook(order_id: str, body: CookBody, player=Depends(from_gateway), rid=Depends(request_id)):
    return jobs.start_cooking(order_id, player, body.ingredients, body.allergies, body.servings, rid)
