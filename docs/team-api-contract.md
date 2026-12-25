# NeedWise shared API contract

Use this contract across the four team branches. The API returns JSON with these exact field names so each person can build their part independently.

## Person 1 owns

- `GET /api/products`
- `GET /api/products/{product_id}`
- `GET /api/products/{product_id}/price-history`

Filters for `GET /api/products` are `search`, `category`, `min_price`, `max_price`, `min_rating`, `in_stock_only`, and `sort`. The sort choices are `price_asc` and `rating_desc`.

## Product shape

```json
{
  "id": 101,
  "seller_id": "seller-01",
  "seller_name": "Dorm Basics",
  "name": "Electric kettle",
  "category": "Kitchen",
  "variant": "1.5 L steel",
  "description": "Compact kettle for a hostel room.",
  "price_bdt": 1350,
  "rating": 4.4,
  "stock_quantity": 12
}
```

Use `id` as the cart item and NeedCart selection key. `seller_id` and `variant` identify the exact listing used for price history.

## FairPrice shape

`GET /api/products/101/price-history` returns `product_id`, `seller_id`, `seller_name`, `product_name`, `variant`, `currency`, `data_label`, `current_price_bdt`, `median_30_day_bdt`, `observation_count`, and `observations`. Each observation has `observed_on` and `price_bdt`. `median_30_day_bdt` is `null` when there is no matching history.

The starter catalog uses illustrative sample data. Keep the sample label visible in the UI and in the demo.

## Other module route prefixes

To reduce merge conflicts, use these route areas for the other features:

- Person 2: `/api/accounts`, `/api/seller`, `/api/messages`
- Person 3: `/api/needcart`
- Person 4: `/api/cart`, `/api/orders`

Implement each area in its own Python file with a FastAPI `APIRouter`. Add its router in `backend/app/main.py`. Avoid editing `catalog.py` unless the team agrees on an API change first.

## Shared data fields

The SQLite `products` table is created in `backend/app/db.py`. Seller tools can add listing actions around its existing fields. If the team needs a new field, agree on its name and update the Pydantic response model, database setup and this contract together.
