from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from statistics import median

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.db import database_session, row_to_product


router = APIRouter(prefix="/api", tags=["catalog and FairPrice"])


class Product(BaseModel):
    id: int
    seller_id: str
    seller_name: str
    name: str
    category: str
    variant: str
    description: str
    price_bdt: int
    rating: float
    stock_quantity: int


class PriceObservation(BaseModel):
    observed_on: str
    price_bdt: int


class PriceHistory(BaseModel):
    product_id: int
    seller_id: str
    seller_name: str
    product_name: str
    variant: str
    currency: str
    data_label: str
    current_price_bdt: int
    median_30_day_bdt: int | None
    observation_count: int
    observations: list[PriceObservation]


@router.get("/products", response_model=list[Product])
def list_products(
    search: str | None = Query(default=None, max_length=80),
    category: str | None = Query(default=None, max_length=40),
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    in_stock_only: bool = False,
    sort: str = Query(default="price_asc", pattern="^(price_asc|rating_desc)$"),
) -> list[dict]:
    """Return catalog listings with the shared filters used by the team."""
    clauses: list[str] = []
    values: list[object] = []

    if search and search.strip():
        search_term = f"%{search.strip()}%"
        clauses.append("(name LIKE ? OR category LIKE ? OR seller_name LIKE ? OR variant LIKE ?)")
        values.extend([search_term] * 4)
    if category and category.strip():
        clauses.append("LOWER(category) = LOWER(?)")
        values.append(category.strip())
    if min_price is not None:
        clauses.append("price_bdt >= ?")
        values.append(min_price)
    if max_price is not None:
        clauses.append("price_bdt <= ?")
        values.append(max_price)
    if min_rating is not None:
        clauses.append("rating >= ?")
        values.append(min_rating)
    if in_stock_only:
        clauses.append("stock_quantity > 0")

    where_sql = " WHERE " + " AND ".join(clauses) if clauses else ""
    order_sql = "rating DESC, price_bdt ASC" if sort == "rating_desc" else "price_bdt ASC, id ASC"
    query = f"SELECT * FROM products{where_sql} ORDER BY {order_sql}"

    try:
        with database_session() as connection:
            rows = connection.execute(query, values).fetchall()
    except sqlite3.Error as error:
        raise HTTPException(status_code=500, detail="Catalog is temporarily unavailable.") from error
    return [row_to_product(row) for row in rows]


@router.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int) -> dict:
    with database_session() as connection:
        row = connection.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    return row_to_product(row)


@router.get("/products/{product_id}/price-history", response_model=PriceHistory)
def get_price_history(product_id: int) -> dict:
    with database_session() as connection:
        product = connection.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if product is None:
            raise HTTPException(status_code=404, detail="Product not found.")

        cutoff = (date.today() - timedelta(days=30)).isoformat()
        rows = connection.execute(
            """SELECT observed_on, price_bdt FROM price_observations
               WHERE product_id = ? AND observed_on >= ?
               ORDER BY observed_on ASC""",
            (product_id, cutoff),
        ).fetchall()

    prices = [row["price_bdt"] for row in rows]
    return {
        "product_id": product["id"],
        "seller_id": product["seller_id"],
        "seller_name": product["seller_name"],
        "product_name": product["name"],
        "variant": product["variant"],
        "currency": "BDT",
        "data_label": "Illustrative sample data",
        "current_price_bdt": product["price_bdt"],
        "median_30_day_bdt": int(median(prices)) if prices else None,
        "observation_count": len(prices),
        "observations": [dict(row) for row in rows],
    }
