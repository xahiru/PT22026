# SmartLib REST API (v1)

Base URL: `/api/v1`. Behind the frontend nginx, `/api/` is proxied to `http://backend:8080`. All bodies are JSON, and timestamps are ISO-8601 UTC.

## Authentication

Send the token from register or login on every protected call:

```
Authorization: Bearer <token>
```

Tokens are HS256 JWTs and expire after `JWT_EXPIRATION` (default 24 h). There is no refresh endpoint: when a call returns 401, log in again.

| Access | Meaning |
|---|---|
| Public | no token needed |
| Auth | any logged-in user (USER or ADMIN) |
| ADMIN | role ADMIN only (otherwise 403) |

## Errors

Every error has the same shape:

```json
{
  "timestamp": "2026-12-13T10:15:30Z",
  "status": 400,
  "error": "Bad Request",
  "message": "Validation failed",
  "path": "/api/v1/books",
  "fieldErrors": [ { "field": "title", "message": "Title is required" } ]
}
```

`fieldErrors` appears only for validation failures. The status codes used are:

- 400: invalid input
- 401: missing, invalid or expired token, or wrong login
- 403: wrong role
- 404: not found, which includes another user's loan
- 409: conflict, such as no copies left, duplicate email, double return or a concurrent edit
- 503: ML service unavailable
- 500: unexpected error (no details are exposed)

## Pagination

List endpoints accept `page` (0-based), `size` (default 20, max 100) and `sort=field,asc|desc`. They return:

```json
{ "content": [ ... ], "page": 0, "size": 20, "totalElements": 42, "totalPages": 3, "first": true, "last": false }
```

---

## Auth

### POST /auth/register: Public → 201

```json
{ "name": "John Smith", "email": "john@example.com", "password": "StrongPassword123" }
```

- `name`: required, 100 characters or fewer.
- `email`: must be a valid address. It is stored in lower case.
- `password`: 8–72 characters.

Any `role` field is ignored, so new accounts are always USER. A duplicate email returns 409.

Response (login returns the same shape):

```json
{
  "token": "eyJhbGciOiJIUzI1NiJ9...",
  "tokenType": "Bearer",
  "expiresAt": "2026-12-14T10:15:30Z",
  "user": { "id": 3, "name": "John Smith", "email": "john@example.com", "role": "USER", "createdAt": "2026-12-13T10:15:30Z" }
}
```

### POST /auth/login: Public → 200

```json
{ "email": "john@example.com", "password": "StrongPassword123" }
```

Wrong email or wrong password both return 401 with the message `Invalid email or password`.

### GET /auth/me: Auth → 200

Returns the `user` object for the token's owner. Use it to restore a session from a saved token.

---

## Books

### GET /books: Public → 200 (paginated)

| Param | Effect |
|---|---|
| `q` | substring of the title **or** author (case-insensitive) |
| `title` | substring of the title |
| `author` | substring of the author |
| `genre` | exact genre (case-insensitive) |
| `available` | `true`: at least one copy on the shelf; `false`: none |
| `includeArchived` | `true` to include archived books (ADMIN only, ignored otherwise) |

The default sort is `title,asc`. Each item is a Book:

```json
{
  "id": 1, "title": "The Hobbit", "author": "J. R. R. Tolkien",
  "description": "A hobbit goes on an adventure.", "isbn": "9780306406157", "publicationYear": 1937,
  "genre": "Fantasy", "predictedGenre": "Fantasy", "predictedGenreConfidence": 0.87,
  "totalCopies": 3, "availableCopies": 2, "available": true, "archived": false,
  "createdAt": "2026-12-13T10:00:00Z", "updatedAt": "2026-12-13T10:05:00Z"
}
```

### GET /books/{id}: Public → 200 / 404

Archived books return 404 unless the caller is an ADMIN.

### GET /books/genres: Public → 200

Distinct genres of the books in the catalogue, sorted, for example `["Fantasy", "Horror", "Science Fiction"]`.

### POST /books: ADMIN → 201

```json
{
  "title": "The Hobbit", "author": "J. R. R. Tolkien",
  "description": "A hobbit goes on an adventure.",
  "isbn": "978-0-306-40615-7", "publicationYear": 1937,
  "genre": "Fantasy", "predictedGenre": "Fantasy", "predictedGenreConfidence": 0.87,
  "totalCopies": 3, "availableCopies": 3
}
```

- `title` and `author` are required, 255 characters or fewer.
- `totalCopies` is required and must be 0 or more.
- `availableCopies` is optional and defaults to `totalCopies`. It must not exceed `totalCopies`.
- `isbn` is optional. When given, it must be a valid ISBN-10 or ISBN-13; it is stored without hyphens.
- `genre` is the final genre the admin chose. `predictedGenre` and `predictedGenreConfidence` are the ML suggestion and its score, kept for reference and shown in the catalogue.

### PUT /books/{id}: ADMIN → 200

Takes the same body as create. Copies that are on loan stay on loan. The new `totalCopies` must cover them (otherwise 409), and `availableCopies` is recalculated as `totalCopies − on loan`. Any `availableCopies` value in the body is ignored.

### DELETE /books/{id}: ADMIN → 200

```json
{ "id": 1, "result": "DELETED" }
```

`result` is `DELETED` when the book had no loans. It is `ARCHIVED` when the book has loan history: the book is hidden from the catalogue but its history is kept. A book with an active loan returns 409.

### PATCH /books/{id}/restore: ADMIN → 200

Un-archives a book and returns the Book.

### POST /books/predict-genre: ADMIN → 200 / 503

```json
{ "title": "Orbital Rescue", "description": "A spaceship crew rescues astronauts on Mars." }
```

Both fields are required: title up to 512 characters, description up to 100,000.

```json
{ "predictedGenre": "Science Fiction", "confidence": 0.5988723667492277 }
```

The current model predicts one of six genres: Science Fiction, Fantasy, Mystery, Historical novel, Horror, Romance novel. `confidence` is the model's top class score; it is not calibrated. The prediction endpoint response itself is not saved. When creating or updating the book, send `predictedGenre` and `predictedGenreConfidence` from that response, and send the chosen value as `genre`. Saved scores are included in book responses and displayed to signed-in users in the catalogue and book details.

If the ML service is down, slow (over 3 s) or returns something invalid, the response is **503** with the message `Genre prediction is unavailable right now; please enter the genre manually`. No prediction is invented. The UI should let the admin type the genre.

---

## Loans

Loan object:

```json
{
  "id": 10, "bookId": 1, "bookTitle": "The Hobbit", "bookAuthor": "J. R. R. Tolkien",
  "userId": 3, "userName": "John Smith", "userEmail": "john@example.com",
  "borrowedAt": "2026-12-13T10:00:00Z", "dueAt": "2026-12-27T10:00:00Z", "returnedAt": null,
  "status": "ACTIVE"
}
```

`status` is one of:

- `ACTIVE`: not yet returned and not due.
- `OVERDUE`: not yet returned and past `dueAt`.
- `RETURNED`.

The loan period is `LOAN_DURATION` (default 14 days).

### POST /loans: Auth → 201

```json
{ "bookId": 1 }
```

The call fails with:

- 404 if the book doesn't exist or is archived.
- 409 if no copies are available.
- 409 if the user already has an active loan for this book.

### GET /loans/my: Auth → 200 (paginated)

The caller's loans, newest first. This is both "my borrowed books" and the borrowing history. Use `status=ACTIVE|OVERDUE|RETURNED` to filter.

### GET /loans/{id}: Auth → 200 / 404

Returns the caller's own loan; an ADMIN can see any loan.

### PATCH /loans/{id}/return: Auth → 200

A user can return their own loans, and an ADMIN can return any loan. Another user's loan returns 404. A loan that was already returned returns 409. On success the call returns the updated loan, with `status` `RETURNED`.

### GET /loans: ADMIN → 200 (paginated)

Filters: `userId`, `bookId`, `status`.

---

## Admin

### GET /dashboard/summary: ADMIN → 200

```json
{
  "totalBooks": 250, "availableBooks": 180, "totalCopies": 600, "availableCopies": 420,
  "activeLoans": 45, "overdueLoans": 6, "registeredUsers": 120
}
```

- `totalBooks`: titles, excluding archived ones.
- `availableBooks`: titles with at least one copy on the shelf.
- `activeLoans`: loans not yet returned, overdue ones included.
- `registeredUsers`: accounts with the USER role.

All values are counted from the database on each call.

### GET /users: ADMIN → 200 (paginated)

Lists users as `user` objects. Passwords are never included.

---

## Health

`GET /actuator/health` is public and returns `{"status":"UP"}` once the database is reachable. Use it for the Compose health check.

## Additions beyond the task guide

These were added for the frontend's convenience and should be confirmed with the frontend developer:

- `GET /auth/me`
- `GET /books/genres`
- `PATCH /books/{id}/restore`
- `GET /loans/{id}`
- `GET /users`
- the `q` search parameter
- `totalCopies`, `availableCopies` and `overdueLoans` in the dashboard
