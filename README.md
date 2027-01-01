# E-Commerce Backend API

A FastAPI and PostgreSQL project for an online store. Customers can use the planned API to browse products, manage a cart and place orders. Administrators manage the catalog, inventory and sales reports.

**Status — In development.** This README describes the target API. Check [Swagger UI](http://127.0.0.1:8000/docs) after starting the application to see which routes are currently available. Payment examples use Sri Lankan rupees (LKR) and target PayHere Sandbox.

## How checkout works

Adding a product to a cart does not reserve it. The checkout service is designed to handle two customers trying to buy the last item at the same time.

1. Lock the customer's cart rows and load the products in product ID order.
2. Lock each product row and check the available stock.
3. Calculate the total from database prices. Save each item's unit price so later catalog changes leave existing orders unchanged.
4. Deduct stock, clear the cart and save the order as `pending_payment` in one transaction. If any item is unavailable, roll back the entire checkout and return `409 Conflict`.
5. Confirm payment only after verifying the provider notification. Restore reserved stock once if an unpaid order expires or is cancelled.

For example, one keyboard at LKR 5,000 and two mice at LKR 2,000 each produce an order total of **LKR 9,000**.

## Technology

| Area | Tools |
| --- | --- |
| HTTP API and validation | Python, FastAPI, Pydantic |
| Data storage | PostgreSQL, SQLAlchemy, Psycopg |
| Schema migrations | Alembic |
| Authentication | PyJWT, pwdlib with Argon2 |
| Planned payment integration | PayHere Sandbox |
| Development and testing | Uvicorn, Pytest, HTTPX |

## Database design

```mermaid
erDiagram
    USERS ||--o{ CART_ITEMS : owns
    PRODUCTS ||--o{ CART_ITEMS : appears_in
    CATEGORIES ||--o{ PRODUCTS : groups
    USERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : identifies
    ORDERS ||--o{ PAYMENTS : has
```

- A unique constraint on `(user_id, product_id)` keeps each product on one cart line per customer.
- Prices and totals use `NUMERIC(12, 2)`. Stock cannot be negative, and item quantities must be positive.
- An order can have multiple payment attempts. The payment provider and provider payment ID together identify an external payment.

## Local setup

Use Python 3.12 and a running PostgreSQL server. Run these commands from the project root on macOS or Linux once the source, dependencies and migrations are in place.

### 1. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Create the database

In `psql`, connect with a PostgreSQL administrator account. Skip this step if the role and database already exist.

```sql
CREATE ROLE shop_user LOGIN;
\password shop_user
CREATE DATABASE ecommerce_db OWNER shop_user;
```

The password prompt sets the database password without putting it in the SQL command history.

### 3. Configure the application

Generate a separate JWT signing secret.

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Create a local `.env` file in the project root. Replace both placeholders with your own values. URL-encode special characters in the database password when building the connection string.

```dotenv
DATABASE_URL=postgresql+psycopg://shop_user:YOUR_DB_PASSWORD@localhost:5432/ecommerce_db
SECRET_KEY=YOUR_GENERATED_JWT_SECRET
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Keep `.env` out of Git. Commit only placeholder values in `.env.example`. When adding PayHere, keep sandbox credentials on the server and use the variable names defined in `app/config.py`.

### 4. Apply migrations and start FastAPI

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or check the service from a second terminal.

```bash
curl http://127.0.0.1:8000/health
```

Expected response: `{"status":"healthy"}`

## Planned API routes

| Method | Path | Access | Action |
| --- | --- | --- | --- |
| POST | `/auth/register` | Public | Create a customer account |
| POST | `/auth/login` | Public | Obtain a bearer token |
| GET | `/products/` | Public | Search and paginate products |
| POST | `/categories/` | Admin | Create a product category |
| POST | `/products/` | Admin | Create a product |
| POST | `/cart/items` | Customer | Add a product |
| GET | `/cart/` | Customer | View the current cart |
| PATCH | `/cart/items/{id}` | Owner | Change the quantity |
| DELETE | `/cart/items/{id}` | Owner | Remove an item |
| POST | `/orders/checkout` | Customer | Reserve stock and create an order |
| GET | `/orders/` | Customer | List personal orders |
| GET | `/orders/{id}` | Owner | View an order |
| GET | `/admin/reports/top-products` | Admin | Rank products by units sold |
| GET | `/admin/reports/low-stock` | Admin | Identify products to restock |

Public registration assigns the `customer` role. An administrator must be provisioned separately. The `get_current_user` dependency authenticates the caller, and `require_admin` checks the role. Cart and order queries must also check ownership.

## Try a purchase in Swagger UI

1. Register a customer through `POST /auth/register`. Click **Authorize** and enter the customer's email in the **username** field.
2. Search the catalog with `GET /products/?search=keyboard&skip=0&limit=20`. An administrator must add a category and an in-stock product first.
3. Submit the following JSON to `POST /cart/items`, replacing `1` with the product ID returned by the search.

```json
{
  "product_id": 1,
  "quantity": 2
}
```

4. Check `GET /cart/`, then call `POST /orders/checkout`. The server calculates the total from the stored price.
5. Retrieve the order using its returned ID. A newly created order should remain in `pending_payment` until payment is verified.

## Testing

Point `DATABASE_URL` at a dedicated test database before running database tests. Apply migrations to that database, then run the test suite.

```bash
alembic upgrade head
python -m pytest -v
```

### Acceptance checklist

- [ ] A duplicate registration returns a conflict.
- [ ] A customer cannot create a product or read another customer's order.
- [ ] Two simultaneous checkouts for the last unit produce exactly one successful order.
- [ ] If one cart item is unavailable, the entire checkout rolls back and the cart remains intact.
- [ ] A catalog price change leaves previously purchased items at their original prices.
- [ ] Repeated payment notifications cannot mark an order paid twice.
- [ ] Cancelling the same unpaid order twice restores inventory only once.

## Roadmap

- Integrate PayHere Sandbox and verify payment notifications against order IDs, amounts and currency.
- Add automatic expiry for unpaid orders and test inventory restoration.
- Run PostgreSQL integration tests in GitHub Actions and package the API with Docker Compose.