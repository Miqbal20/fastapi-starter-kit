# FastAPI Starter Template 🚀

A modern, production-ready starter template for building high-performance REST APIs with FastAPI, SQLAlchemy 2.x, Pydantic v2, and Alembic. It features a scalable directory structure, robust configuration management, and interchangeable database engines out-of-the-box (SQLite vs PostgreSQL).

## Features ✨

- **FastAPI**: Modern, fast (high-performance), web framework for building APIs with Python 3.11+.
- **Poetry**: Deterministic dependency management.
- **Pydantic v2**: Advanced data validation, serialization, and settings management (`pydantic-settings`).
- **SQLAlchemy 2.x**: Fully typed `Mapped` and `mapped_column` ORM structure.
- **Alembic**: Database migrations made easy.
- **Flexible Database Engine**: Toggle instantly between **SQLite** (for quick local development) and **PostgreSQL** (for production) via `.env`.
- **CORS Setup**: Ready-to-go Cross-Origin Resource Sharing.
- **Layered Architecture**: separation of concerns into `core`, `models`, `schemas`, and `api` endpoints.

---

## 📂 Project Structure

```bash
├── alembic.ini           # Alembic configuration
├── pyproject.toml        # Poetry dependencies
├── .env.example          # Environment variables template
├── alembic/              # Database migration scripts
└── app/
    ├── main.py           # FastAPI application factory & entry point
    ├── core/
    │   ├── config.py       # Pydantic v2 Settings config
    │   ├── database.py     # SQLAlchemy engine & session maker
    │   └── dependencies.py # FastAPI DI deps (e.g., get_db)
    ├── models/           # SQLAlchemy 2.x ORM models
    ├── schemas/          # Pydantic v2 models (Request/Response)
    └── api/
        └── v1/           # API Routers version 1
            ├── products.py
            └── transactions.py
```

---

## 🛠️ Prerequisites

- **Python 3.11+**
- **Poetry** (Install via `pip install poetry` or official installer)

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
    *By default, the `.env` uses SQLite.*
4. **Run database migrations:**
    ```bash
    poetry run alembic upgrade head
    ```
5. **Start the development server:**
    ```bash
    poetry run uvicorn app.main:app --reload
    ```
    The API will be running at [http://127.0.0.1:8000](http://127.0.0.1:8000)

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
_Requires Header: `X-Consumer-ID` (int)_

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/transactions` | Get list of transactions for the user |
| `POST` | `/api/v1/transactions` | Create a new transaction with items |
| `GET` | `/api/v1/transactions/{id}`| Get specific transaction by ID |

---

## 📄 License & Contributing

This template is open-sourced under the **GPL-3.0-or-later** license. Feel free to extend, fork, and adapt it for your needs!