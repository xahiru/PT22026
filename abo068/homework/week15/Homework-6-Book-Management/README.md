# Homework 6 — Multi-Container Online Book Management System

**Shelfwise** is a complete three-service web application for managing a campus library catalog. Each tier runs in its own container: an Nginx frontend, a Flask REST API, and MySQL.

## Chosen application

**Online Book Management System.**

Users can:

- Browse a card-based catalog
- Search by title, author, ISBN, or category
- Filter by category and sort by title, author, year, or recency
- Add a book through a modal form
- Edit an existing record
- Delete a record
- See live inventory statistics (titles, copies, available copies, copies on loan)
- See the API connection status and clear validation errors

## Architecture

```text
Browser
   │  http://localhost:8085
   ▼
Nginx frontend container        book-week15-web
   │  /api/ → http://backend:5000
   ▼
Flask REST API container        book-week15-api
   │  db:3306
   ▼
MySQL 8.0 container             book-week15-db
   │
   └── named volume book-week15-data
```

- **Frontend:** static HTML/CSS/JavaScript served by Nginx; Nginx reverse-proxies `/api/` to the backend service.
- **Backend:** Flask + PyMySQL, served by Gunicorn, with validation, CRUD endpoints, and error handling.
- **Database:** MySQL 8.0 with a dedicated schema, unique ISBN constraint, and check constraints.
- **Network:** explicit bridge network `book-week15-network`.
- **Persistence:** named volume `book-week15-data`.
- **Configuration:** `.env` with local defaults also repeated in Compose.

## Services and ports

| Service | Image | Host port | Purpose |
| --- | --- | --- | --- |
| `frontend` | `abo068/book-frontend:week15` (Nginx) | **8085 → 80** | Web interface + `/api/` reverse proxy |
| `backend` | `abo068/book-backend:week15` (Flask) | **5001 → 5000** | REST API |
| `db` | `mysql:8.0` | internal 3306 | MySQL database |

## Project layout

```text
Homework-6-Book-Management/
├── docker-compose.yml
├── .env.example
├── database/init.sql
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py
│   └── tests/test_helpers.py
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    └── site/
        ├── index.html
        ├── styles.css
        ├── app.js
        └── favicon.svg
```

## Start the stack

```bash
cp .env.example .env      # optional; Compose already has local defaults
docker compose up -d --build
docker compose ps
```

Then open <http://localhost:8085>.

The first database start runs `database/init.sql`, which creates the `books` table and inserts eight real book records. During verification, the book **“The Art of Forecasting”** was added and edited through the UI, bringing the demo catalog to nine titles.

### Environment variables

| Variable | Default | Used by |
| --- | --- | --- |
| `DB_HOST` | `db` | Flask API |
| `DB_PORT` | `3306` | Flask API |
| `DB_NAME` | `book_db` | Flask API |
| `DB_USER` | `book_app` | Flask API |
| `DB_PASSWORD` | `book_pass` | Flask API |
| `MYSQL_DATABASE` | `book_db` | MySQL |
| `MYSQL_USER` | `book_app` | MySQL |
| `MYSQL_PASSWORD` | `book_pass` | MySQL |
| `MYSQL_ROOT_PASSWORD` | `root_pass` | MySQL |

## REST API

The API is available directly at <http://localhost:5001> and through the frontend at <http://localhost:8085/api>.

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/api/health` | API and database health |
| `GET` | `/api/stats` | Inventory totals and categories |
| `GET` | `/api/books` | List books; supports `q`, `category`, and `sort` |
| `GET` | `/api/books/<id>` | Get one book |
| `POST` | `/api/books` | Create a book |
| `PUT` | `/api/books/<id>` | Update a book |
| `DELETE` | `/api/books/<id>` | Delete a book |

Supported `sort` values: `title`, `author`, `year`, `recent`.

### Examples

```bash
# Catalog, filters, and sorting
curl "http://localhost:5001/api/books?q=design&category=Design&sort=year"

# Inventory statistics
curl http://localhost:5001/api/stats

# Create a book
curl -X POST http://localhost:5001/api/books \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Refactoring",
    "author": "Martin Fowler",
    "isbn": "9780134757599",
    "category": "Software Engineering",
    "publication_year": 2018,
    "copies_total": 2,
    "copies_available": 2
  }'

# Update a book (replace BOOK_ID with the id returned by the create request)
curl -X PUT http://localhost:5001/api/books/BOOK_ID \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Refactoring",
    "author": "Martin Fowler",
    "isbn": "9780134757599",
    "category": "Software Engineering",
    "publication_year": 2018,
    "copies_total": 3,
    "copies_available": 2
  }'

# Delete a book (replace BOOK_ID)
curl -X DELETE http://localhost:5001/api/books/BOOK_ID

# Health through the frontend proxy
curl http://localhost:8085/api/health
```

ISBNs are normalised by removing spaces and hyphens before storage. The API accepts ISBN-10 and ISBN-13 values, rejects duplicate ISBNs, and returns field-level 422 errors for invalid input.

## Exercise tasks

```bash
# Build and start all three containers
docker compose up -d --build

# Verify frontend → backend → database communication
docker compose ps
curl http://localhost:8085/api/health
curl http://localhost:5001/api/books

# View logs and inspect running containers
docker compose logs --tail=50 frontend
docker compose logs --tail=50 backend
docker compose logs --tail=20 db
docker ps

# Restart everything and verify that the catalog is preserved
docker compose down
docker compose up -d
curl "http://localhost:5001/api/books?q=Forecasting"
```

`docker compose down` removes the containers and the custom network but keeps `book-week15-data`. Use `docker compose down -v` only when you intentionally want to lose the catalog.

## Persistence verification

A new title, “The Art of Forecasting”, was added through the browser and then changed to 3 available copies out of 4. After `docker compose down` and `docker compose up -d`, it is still present and the statistics remain at 9 titles and 30 total copies. Screenshots are listed below.

## Tests

```bash
docker run --rm abo068/book-backend:week15 \
  python -m unittest discover -s tests -v
```

The browser session additionally verified adding, editing, searching, category filtering, and deleting a temporary record through the real UI.

## Screenshots

- [`../screenshots/homework6/home.png`](../screenshots/homework6/home.png)
- [`../screenshots/homework6/catalog-full.png`](../screenshots/homework6/catalog-full.png)
- [`../screenshots/homework6/add-dialog-filled.png`](../screenshots/homework6/add-dialog-filled.png)
- [`../screenshots/homework6/edit-dialog.png`](../screenshots/homework6/edit-dialog.png)
- [`../screenshots/homework6/search.png`](../screenshots/homework6/search.png)
- [`../screenshots/homework6/filter-data-science.png`](../screenshots/homework6/filter-data-science.png)
- [`../screenshots/terminal/homework6.png`](../screenshots/terminal/homework6.png)

## Notes

- The UI is plain HTML/CSS/JavaScript, so the frontend image stays very small.
- The backend runs as an unprivileged `appuser`; both backend and frontend images have health checks.
- Compose starts the frontend only after the API is healthy, and the API only after MySQL is healthy.
- `.env` is ignored by Git; `.env.example` is committed.
