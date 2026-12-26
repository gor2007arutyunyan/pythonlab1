"""HTTP-слой: принимает запросы и вызывает методы Store."""

import json
import os
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictInt, StrictStr

from store import Store, StoreError


class ReservationIn(BaseModel):
    id: StrictStr = Field(pattern=r"^[A-Za-z0-9_-]+$")
    sku: StrictStr
    quantity: StrictInt  # "< 1" проверяет Store, чтобы вернуть invalid_quantity


def create_app(config_path: str | None = None) -> FastAPI:
    path = config_path or os.getenv("APP_CONFIG", "examples/config.json")
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    store = Store(config["stock"])
    api = FastAPI(title="Последняя коробка")

    @api.exception_handler(StoreError)
    async def store_error(request: Request, error: StoreError) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.code})

    # async: запросы обрабатываются в одном потоке, гонок за остаток нет
    @api.post("/reservations", status_code=201)
    async def reserve(body: ReservationIn) -> dict:
        store.reserve(body.id, body.sku, body.quantity)
        return {"id": body.id}

    @api.delete("/reservations/{reservation_id}", status_code=204)
    async def cancel(reservation_id: str) -> Response:
        store.cancel(reservation_id)
        return Response(status_code=204)

    @api.get("/state")
    async def state() -> dict:
        return store.state()

    return api


app = create_app()
