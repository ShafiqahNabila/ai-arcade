from fastapi import Depends, FastAPI

import jobs
from arcade import from_gateway

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/orders")
def new_order(player=Depends(from_gateway)):
    raise NotImplementedError


@app.get("/orders/{order_id}")
def get_order(order_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/orders/{order_id}/cook")
def cook(order_id: str, player=Depends(from_gateway)):
    raise NotImplementedError
