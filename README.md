# FastAPI Starter Template 🚀

A modern, production-ready starter template for building high-performance REST APIs with FastAPI, SQLAlchemy 2.x, Pydantic v2, and Alembic. It features a scalable directory structure, robust configuration management, and interchangeable database engines out-of-the-box (SQLite vs PostgreSQL).

## Features ✨

- **FastAPI**: Modern, fast (high-performance), web framework for building APIs with Python 3.11+.
- **Poetry**: Deterministic dependency management.
- **Pydantic v2**: Advanced data validation, serialization, and settings management (`pydantic-settings`).
- **SQLAlchemy 2.x**: Fully typed `Mapped` and `mapped_column` ORM structure.
- **Alembic**: Database migrations made easy.
- **Flexible Database Engine**: Toggle instantly between **SQLite** (for quick local development) and **PostgreSQL** (for production) via `.env`.
- **CORS**: Allowed origins configured with `CORS_ORIGINS`.
- **Auth and RBAC**: JWT access tokens, rotating refresh tokens, Argon2id passwords, permission checks on every route.
- **Login protection**: temporary lockout per account and per IP.
- **Logs**: JSON to stdout and a rotating file, plus an `audit_log` table for security events.
- **Consistent errors**: RFC 9457 problem details with a request ID.
- **Health checks**: `/health/live` and `/health/ready`.
- **Layered Architecture**: domain modules with router, service, and repository layers.

---

## 📂 Project Structure

```bash
├── alembic.ini
├── pyproject.toml        # Project metadata and dependencies
├── .env.example          # Environment variables template
├── alembic/              # Database migrations
├── app/
│   ├── main.py           # Application factory and wiring
│   ├── api/              # Versioned router, health checks, shared HTTP dependencies
│   ├── core/             # Config, database, errors, logging, middleware
│   ├── shared/           # Response envelope and pagination
│   └── modules/          # One folder per domain
│       ├── products/     # router → service → repository → models, schemas
│       └── transactions/
└── tests/
```

Domains: `auth`, `users` (roles and permissions), `audit`, `products`, `transactions`.

To add a domain, create a folder under `app/modules/`, register its router in
`app/api/v1.py`, and import its models in `app/modules/models.py`.

---

## 🛠️ Prerequisites

- **Python 3.11+**
- **Poetry 2.2+**

---

## 🚀 Setup & Installation

1. **Clone the repository** (if applicable) and enter the directory.
2. **Install dependencies** using Poetry:
    ```bash
    poetry install
    ```
3. **Set up environment variables:**
    ```bash
    cp .env.example .env
    ```
    *By default, the `.env` uses SQLite.* Set `JWT_SECRET` (required), for example with `openssl rand -hex 32`.
4. **Run database migrations:**
    ```bash
    poetry run alembic upgrade head
    ```
    Then create the roles and your first admin (the password is prompted):
    ```bash
    poetry run python -m app.cli seed
    poetry run python -m app.cli create-admin you@example.com
    ```
5. **Start the development server:**
    ```bash
    poetry run uvicorn app.main:app --reload
    ```
    The API will be running at [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## ✅ Quality checks

```bash
poetry run pytest
poetry run ruff check .
poetry run ruff format --check .
poetry run mypy
```

---

## 🗄️ Database Toggle (SQLite vs PostgreSQL)

Changing your database from SQLite to PostgreSQL is as simple as managing your `.env` file. No code changes are required.

Open your `.env` file and look for `DB_ENGINE`:

### For SQLite (Default)
```ini
DB_ENGINE=sqlite
SQLITE_URL=sqlite:///./dev.db
```

### For PostgreSQL
Comment out the SQLite variables and provide PostgreSQL credentials:
```ini
DB_ENGINE=postgresql
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASS=password
DB_NAME=fastapi_db
```
*After changing the engine, remember to re-run your Alembic migrations for the new database: `poetry run alembic upgrade head`.*

---

## 📚 API Reference

List endpoints accept `limit` (default 20, max 100) and `offset`.

Once the server is running, the interactive OpenAPI documentation is available at:
👉 **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**


### Products (`/api/v1/products`)
| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/products` | Get list of all products |
| `POST` | `/api/v1/products` | Create a new product |
| `GET` | `/api/v1/products/{id}` | Get a specific product by ID |
| `PUT` | `/api/v1/products/{id}` | Update a specific product |
| `DELETE` | `/api/v1/products/{id}` | Delete a specific product |

### Transactions (`/api/v1/transactions`)
_Customers see their own transactions; staff and admins see all._

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/transactions` | Get list of transactions for the user |
| `POST` | `/api/v1/transactions` | Create a new transaction with items |
| `GET` | `/api/v1/transactions/{id}`| Get specific transaction by ID |

---

## 🔐 Auth and roles

Every endpoint needs `Authorization: Bearer <access_token>` except register, login, refresh,
logout, and the health checks. In `/docs`, use **Authorize** with your email as the username.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Create a `customer` account |
| `POST` | `/api/v1/auth/login` | Form fields `username` (email) and `password` |
| `POST` | `/api/v1/auth/refresh` | Exchange a refresh token for a new pair (single use) |
| `POST` | `/api/v1/auth/logout` | Revoke the session's refresh tokens |
| `GET` | `/api/v1/auth/me` | Current user, roles, and permissions |
| `GET` | `/api/v1/users` | List users (`user.list`) |
| `PUT` | `/api/v1/users/{id}/roles` | Replace a user's roles (`role.assign`) |
| `PATCH` | `/api/v1/users/{id}/status` | Activate or deactivate (`user.update`) |
| `GET` | `/api/v1/roles` | Roles and their permissions (`role.view`) |
| `GET` | `/api/v1/audit-logs` | Security events (`audit.view`) |

| Role | Permissions |
|---|---|
| `customer` | `product.view`, `transaction.create`, `transaction.view.own` |
| `staff` | customer + `product.create/update/delete`, `transaction.view.any` |
| `admin` | everything |

Roles live in `app/core/permissions.py`; run `python -m app.cli seed` after editing.

**Lockout:** after 5 attempts on one account, or 20 from one IP, login returns `429` for
15 minutes. Anyone who knows an email address can therefore lock it temporarily.

---

## 🚢 Production notes

- Behind a proxy, run `uvicorn --proxy-headers --forwarded-allow-ips=<proxy ip>`, otherwise all
  clients share one IP for lockout purposes.
- With several workers, set `LOG_FILE=` (empty) and collect stdout: file rotation is single-process.
- `audit_log` and `login_attempt` grow over time; schedule a retention cleanup.
- A logged-out access token stays valid until it expires (15 minutes by default).

---

## 📄 License & Contributing

This template is open-sourced under the **GPL-3.0-or-later** license. Feel free to extend, fork, and adapt it for your needs!