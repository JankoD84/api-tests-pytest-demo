"""Demo Shop API: the system under test.

Small on purpose, but with the behaviour real APIs have: auth, validation,
ownership rules, idempotency and a slow endpoint. State lives in memory and
resets when the process starts.
"""
from __future__ import annotations

import asyncio
import secrets
import uuid
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI(title="Demo Shop API", version="1.0.0")

USERS = {"alice": "alice-pass", "bob": "bob-pass"}
PRODUCTS = {
    1: {"id": 1, "name": "Release Checklist", "price_eur": 19.0, "in_stock": True},
    2: {"id": 2, "name": "On-call Kit", "price_eur": 29.0, "in_stock": True},
    3: {"id": 3, "name": "Audit Toolkit", "price_eur": 29.0, "in_stock": False},
}
TOKENS: dict[str, str] = {}
ORDERS: dict[str, dict] = {}
IDEMPOTENCY: dict[tuple[str, str], str] = {}


class Credentials(BaseModel):
    username: str
    password: str


class OrderIn(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=10)


def current_user(authorization: Annotated[str | None, Header()] = None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing bearer token")
    user = TOKENS.get(authorization.removeprefix("Bearer "))
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid token")
    return user


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/auth/token")
def token(creds: Credentials) -> dict:
    if USERS.get(creds.username) != creds.password:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid credentials")
    value = secrets.token_urlsafe(24)
    TOKENS[value] = creds.username
    return {"access_token": value, "token_type": "bearer"}


@app.get("/products")
def list_products(in_stock: bool | None = None) -> list[dict]:
    items = list(PRODUCTS.values())
    if in_stock is not None:
        items = [p for p in items if p["in_stock"] is in_stock]
    return items


@app.get("/products/{product_id}")
def get_product(product_id: int) -> dict:
    product = PRODUCTS.get(product_id)
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "product not found")
    return product


@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(
    order: OrderIn,
    user: Annotated[str, Depends(current_user)],
    idempotency_key: Annotated[str | None, Header()] = None,
) -> dict:
    if idempotency_key and (user, idempotency_key) in IDEMPOTENCY:
        return ORDERS[IDEMPOTENCY[(user, idempotency_key)]]
    product = PRODUCTS.get(order.product_id)
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "product not found")
    if not product["in_stock"]:
        raise HTTPException(status.HTTP_409_CONFLICT, "product out of stock")
    order_id = str(uuid.uuid4())
    ORDERS[order_id] = {
        "id": order_id,
        "owner": user,
        "product_id": product["id"],
        "quantity": order.quantity,
        "total_eur": round(product["price_eur"] * order.quantity, 2),
        "status": "created",
    }
    if idempotency_key:
        IDEMPOTENCY[(user, idempotency_key)] = order_id
    return ORDERS[order_id]


@app.get("/orders/{order_id}")
def get_order(order_id: str, user: Annotated[str, Depends(current_user)]) -> dict:
    order = ORDERS.get(order_id)
    # Someone else's order answers 404, not 403, so ids of other users can't be probed.
    if order is None or order["owner"] != user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "order not found")
    return order


@app.get("/slow")
async def slow(delay_ms: Annotated[int, Query(ge=0, le=5000)] = 1000) -> dict:
    await asyncio.sleep(delay_ms / 1000)
    return {"delayed_ms": delay_ms}
