# SmartLib database schema

PostgreSQL. Hibernate creates the schema from the entities (`SPRING_JPA_HIBERNATE_DDL_AUTO=update` by default). For the final deployment the team should agree on a migration tool (Flyway or Liquibase) and switch to `validate`.

```mermaid
erDiagram
    users ||--o{ loans : borrows
    books ||--o{ loans : "is lent in"

    users {
        bigint id PK
        varchar(100) name
        varchar(254) email UK
        varchar(100) password "BCrypt hash"
        varchar(10) role "USER | ADMIN"
        timestamptz created_at
    }
    books {
        bigint id PK
        varchar(255) title
        varchar(255) author
        text description
        varchar(13) isbn "normalised, optional"
        int publication_year
        varchar(100) genre "final genre"
        varchar(100) predicted_genre "ML suggestion"
        double predicted_genre_confidence "ML score, nullable and uncalibrated"
        int total_copies
        int available_copies
        boolean archived
        bigint version "optimistic lock"
        timestamptz created_at
        timestamptz updated_at
    }
    loans {
        bigint id PK
        bigint user_id FK
        bigint book_id FK
        timestamptz borrowed_at
        timestamptz due_at
        timestamptz returned_at "null while active"
        varchar(10) status "ACTIVE | RETURNED"
    }
```

## Constraints and indexes

| Table | Constraint |
|---|---|
| users | `uk_users_email` unique email (stored lower-case) |
| books | `ck_books_copies`: `total_copies >= 0 AND available_copies >= 0 AND available_copies <= total_copies` |
| books | indexes on `genre`, `isbn` |
| loans | `fk_loans_user` → `users(id)`, `fk_loans_book` → `books(id)` |
| loans | indexes on `user_id`, `book_id`, `status` |

## Rules the schema supports

- **Overdue is derived, not stored.** A loan is `OVERDUE` when its status is `ACTIVE` and `due_at` has passed, so the value can't go stale.
- **Books with loan history are archived, not deleted.** The foreign keys from `loans` stay valid. A book that still has an active loan cannot be removed.
- **Concurrency.** Borrowing takes a `SELECT … FOR UPDATE` lock on the book row. Returning locks the loan row, then the book row. Two people can't both get the last copy, and a loan can't be returned twice.
