from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BACKEND_DIR / "data"
DB_PATH = DATA_DIR / "needwise.sqlite3"


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def database_session():
    connection = connect()
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database() -> None:
    with database_session() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                seller_id TEXT NOT NULL,
                seller_name TEXT NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                variant TEXT NOT NULL,
                description TEXT NOT NULL,
                price_bdt INTEGER NOT NULL CHECK (price_bdt >= 0),
                rating REAL NOT NULL CHECK (rating >= 0 AND rating <= 5),
                stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0)
            );

            CREATE TABLE IF NOT EXISTS price_observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                observed_on TEXT NOT NULL,
                price_bdt INTEGER NOT NULL CHECK (price_bdt >= 0)
            );

            CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
            CREATE INDEX IF NOT EXISTS idx_price_observations_product_date
                ON price_observations(product_id, observed_on);
            """
        )

        # Add the sample catalog only once. The seed is clearly labeled in the UI.
        if connection.execute("SELECT COUNT(*) FROM products").fetchone()[0] > 0:
            return

        products = [
            (101, "seller-01", "Dorm Basics", "Electric kettle", "Kitchen", "1.5 L steel", "Compact kettle for a hostel room.", 1350, 4.4, 12),
            (102, "seller-02", "Soft Home", "Single bedsheet", "Bedding", "Single, cotton blend", "Easy-care single bedsheet.", 1190, 4.2, 8),
            (103, "seller-01", "Dorm Basics", "Laundry basket", "Storage", "Foldable, medium", "Lightweight basket for laundry.", 690, 4.0, 10),
            (104, "seller-02", "Soft Home", "Desk lamp", "Study", "LED, white", "Small desk lamp for reading.", 890, 4.5, 9),
            (105, "seller-03", "Study Corner", "Study desk", "Study", "Compact, wood finish", "Compact desk for a laptop and books.", 4250, 4.3, 5),
            (106, "seller-03", "Study Corner", "Notebook set", "Study", "Three notebooks", "Three notebooks for class notes.", 360, 4.1, 20),
            (107, "seller-01", "Dorm Basics", "Water bottle", "Kitchen", "750 ml, blue", "Reusable bottle for everyday use.", 480, 4.2, 14),
            (108, "seller-02", "Soft Home", "Pillow", "Bedding", "Standard, medium", "Standard pillow for a single bed.", 720, 4.0, 7),
        ]
        connection.executemany(
            """INSERT INTO products
               (id, seller_id, seller_name, name, category, variant, description,
                price_bdt, rating, stock_quantity)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            products,
        )

        today = date.today()
        # Each product gets three illustrative observations inside the past 30 days.
        offsets = (25, 13, 4)
        for product_id, *_rest, current_price, _rating, _stock in products:
            history_prices = (current_price + 150, current_price + 50, current_price)
            connection.executemany(
                """INSERT INTO price_observations (product_id, observed_on, price_bdt)
                   VALUES (?, ?, ?)""",
                [
                    (product_id, (today - timedelta(days=days)).isoformat(), price)
                    for days, price in zip(offsets, history_prices)
                ],
            )


def row_to_product(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "seller_id": row["seller_id"],
        "seller_name": row["seller_name"],
        "name": row["name"],
        "category": row["category"],
        "variant": row["variant"],
        "description": row["description"],
        "price_bdt": row["price_bdt"],
        "rating": row["rating"],
        "stock_quantity": row["stock_quantity"],
    }
