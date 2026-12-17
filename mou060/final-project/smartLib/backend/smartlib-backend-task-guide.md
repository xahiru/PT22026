# SmartLib — Backend Developer Task Guide

## 1. Project Overview

**Project Name:** SmartLib — Intelligent Library Management System

**Your Role:** Backend Developer

**Technologies:**
- Java
- Spring Boot
- Spring Web
- Spring Data JPA
- Spring Security
- PostgreSQL
- Maven
- REST APIs

SmartLib is a web-based library management system that allows users to browse books, borrow books, return books, and view borrowing history. Administrators can manage books, users, and borrowing records.

The system also includes a Machine Learning feature that predicts a book's genre based on its title and description.

Your responsibility is to build the backend, implement the REST APIs, manage database operations, implement business logic, and integrate the Python ML service.

**Important:** You are responsible for the backend only. The frontend developer handles React, the ML developer handles the model, and the group leader handles Docker Compose and overall deployment integration.

---

## 2. Main Objectives

You must:

1. Create a Spring Boot backend.
2. Design and implement RESTful APIs.
3. Integrate PostgreSQL.
4. Design database entities and relationships.
5. Implement authentication and authorization.
6. Implement book management.
7. Implement borrowing and returning operations.
8. Integrate the Python ML prediction service.
9. Validate requests and handle errors.
10. Write backend tests.
11. Prepare a Dockerfile for your backend.
12. Document the APIs for the frontend developer.

---

## 3. Application Roles

The system has two main roles.

### A. Normal User

A normal user can:

- Register.
- Log in.
- Browse books.
- Search books.
- Filter books by genre.
- View book details.
- Borrow available books.
- View their borrowed books.
- Return books according to the agreed workflow.
- View borrowing history.

### B. Administrator

An administrator can:

- Log in.
- Add books.
- Edit books.
- Delete or archive books.
- View all books.
- Manage borrowing records.
- Process book returns if authorized by the agreed workflow.
- View registered users if that feature is implemented.
- View dashboard statistics.

Enforce these permissions in Spring Security and backend business logic. Hiding buttons in React is not sufficient security.

---

## 4. Recommended Backend Architecture

Use a clean layered architecture.

```text
backend/
│
├── src/
│   ├── main/
│   │   ├── java/com/smartlib/
│   │   │   ├── config/
│   │   │   ├── security/
│   │   │   ├── controller/
│   │   │   ├── dto/
│   │   │   ├── entity/
│   │   │   ├── repository/
│   │   │   ├── service/
│   │   │   ├── client/
│   │   │   ├── exception/
│   │   │   └── SmartLibApplication.java
│   │   │
│   │   └── resources/
│   │       └── application.yml
│   │
│   └── test/
│
├── pom.xml
├── Dockerfile
└── .env.example
```

Responsibilities of each layer:

- **Controller:** Receives HTTP requests and returns responses.
- **Service:** Implements business logic.
- **Repository:** Communicates with PostgreSQL.
- **Entity:** Represents database tables.
- **DTO:** Defines API request and response structures.
- **Security:** Handles authentication and authorization.
- **Client:** Communicates with the Python ML service.
- **Exception:** Handles application errors consistently.

Do not put all application logic inside controllers.

---

## 5. Database Design

Use PostgreSQL as the main database.

Start with three main entities.

### A. User Entity

Suggested fields:

| Field | Type | Description |
|---|---|---|
| id | Long | Primary key |
| name | String | Full name |
| email | String | Unique email |
| password | String | Hashed password |
| role | Enum | USER or ADMIN |
| createdAt | Timestamp | Registration date |

Never store passwords in plaintext. Use BCrypt or another secure password-hashing mechanism.

### B. Book Entity

Suggested fields:

| Field | Type | Description |
|---|---|---|
| id | Long | Primary key |
| title | String | Book title |
| author | String | Book author |
| description | Text | Book description |
| isbn | String | ISBN, optional |
| publicationYear | Integer | Publication year, optional |
| genre | String | Final book genre |
| predictedGenre | String | ML prediction, optional |
| totalCopies | Integer | Total copies |
| availableCopies | Integer | Available copies |
| createdAt | Timestamp | Creation date |
| updatedAt | Timestamp | Last update |

### C. Loan Entity

Suggested fields:

| Field | Type | Description |
|---|---|---|
| id | Long | Primary key |
| userId | Long | Borrowing user |
| bookId | Long | Borrowed book |
| borrowedAt | Timestamp | Borrow date |
| dueAt | Timestamp | Due date |
| returnedAt | Timestamp | Return date |
| status | Enum | ACTIVE, RETURNED, OVERDUE |

### Relationships

- One user can have multiple loans.
- One book can appear in multiple loans.
- Each loan belongs to one user and one book.

Use foreign keys and appropriate database constraints.

Create a database schema or ER diagram and share it with the group before implementation.

---

## 6. Authentication and Authorization

Implement:

- User registration.
- User login.
- Password hashing.
- Secure authentication.
- Role-based authorization.

JWT authentication is a suitable option if agreed with the team.

Suggested API endpoints:

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/v1/auth/register` | Public |
| POST | `/api/v1/auth/login` | Public |

Example registration request:

```json
{
  "name": "John Smith",
  "email": "john@example.com",
  "password": "StrongPassword123"
}
```

Example login request:

```json
{
  "email": "john@example.com",
  "password": "StrongPassword123"
}
```

The login response should contain the agreed authentication token or session information.

Do not allow users to assign themselves the ADMIN role through public registration.

---

## 7. Book Management APIs

Implement the following operations:

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/v1/books` | Public or authenticated |
| GET | `/api/v1/books/{id}` | Public or authenticated |
| POST | `/api/v1/books` | ADMIN |
| PUT | `/api/v1/books/{id}` | ADMIN |
| DELETE | `/api/v1/books/{id}` | ADMIN |

Required functionality:

- Retrieve all books.
- Retrieve a book by ID.
- Search by title.
- Search by author.
- Filter by genre.
- Filter by availability.
- Add a book.
- Update a book.
- Delete or archive a book.

Use pagination for the book list if practical.

Validate:
- Title is not empty.
- Author is not empty.
- Total copies cannot be negative.
- Available copies cannot exceed total copies.
- ISBN is valid when provided.
- A book cannot be deleted in a way that breaks existing borrowing records.

---

## 8. Borrowing and Returning APIs

Suggested endpoints:

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/v1/loans` | USER |
| GET | `/api/v1/loans/my` | USER |
| GET | `/api/v1/loans` | ADMIN |
| PATCH | `/api/v1/loans/{id}/return` | USER/ADMIN according to policy |

### Borrowing logic

When a user borrows a book:

1. Verify that the user is authenticated.
2. Retrieve the requested book.
3. Check whether a copy is available.
4. Reject the request if no copies are available.
5. Create a loan record.
6. Decrease the available copy count.
7. Save the changes in one database transaction.
8. Return the loan information.

### Returning logic

When a book is returned:

1. Retrieve the loan.
2. Verify the user's permission.
3. Check that the loan is active.
4. Update its status to RETURNED.
5. Record the return date.
6. Increase the available copy count exactly once.
7. Save the changes in one transaction.

Prevent double borrowing of the final available copy and double returns. Use appropriate transaction and concurrency controls.

Agree on the borrowing duration with the group. A 14-day period is a possible project rule, not a fixed assignment requirement.

---

## 9. Machine Learning Integration

The ML developer is responsible for building and training the model.

Your responsibility is to communicate with the Python FastAPI service.

The ML service predicts a book genre from:

- Book title.
- Book description.

### Proposed internal ML API

The ML developer should expose:

```http
POST http://ml-service:8000/predict
```

Request:

```json
{
  "title": "Example Book",
  "description": "A short description of the book."
}
```

Response:

```json
{
  "predicted_genre": "Fantasy",
  "confidence": 0.87
}
```

The response fields must be confirmed with the ML developer. The confidence field should only be used if the model actually provides a meaningful probability.

### Your backend responsibilities

1. Create an HTTP client for the ML service.
2. Send the title and description.
3. Receive the predicted genre.
4. Validate the response.
5. Return the result to the frontend.
6. Handle ML-service errors and timeouts.

Suggested public backend endpoint:

```http
POST /api/v1/books/predict-genre
```

Example backend response:

```json
{
  "predictedGenre": "Fantasy",
  "confidence": 0.87
}
```

Do not fabricate predictions if the ML service is unavailable.

If prediction fails, return a clear error or allow an administrator to enter a genre manually, according to the agreed workflow.

The frontend must never call the ML service directly.

---

## 10. Admin Dashboard API

If included in the agreed scope, implement:

```http
GET /api/v1/dashboard/summary
```

Example response:

```json
{
  "totalBooks": 250,
  "availableBooks": 180,
  "activeLoans": 45,
  "registeredUsers": 120
}
```

These numbers must be calculated from actual database records, not hardcoded.

---

## 11. Error Handling and Validation

Implement consistent API errors.

Examples:

- 400 — Invalid request.
- 401 — Unauthorized.
- 403 — Forbidden.
- 404 — Resource not found.
- 409 — Conflict, such as unavailable book or duplicate email.
- 500 — Unexpected server error.
- 503 — ML service unavailable, where appropriate.

Use Spring validation annotations and centralized exception handling with `@RestControllerAdvice`.

Never expose internal stack traces, passwords, database credentials, or sensitive information in API responses.

---

## 12. Configuration and Docker Preparation

The group leader owns the root Docker Compose file.

You must prepare a backend Dockerfile and make your application configurable through environment variables.

Suggested configuration:

```yaml
spring:
  datasource:
    url: ${SPRING_DATASOURCE_URL:jdbc:postgresql://localhost:5432/library_db}
    username: ${SPRING_DATASOURCE_USERNAME:postgres}
    password: ${SPRING_DATASOURCE_PASSWORD:password}

  jpa:
    hibernate:
      ddl-auto: update
    open-in-view: false

ml:
  service:
    url: ${ML_SERVICE_URL:http://localhost:8000}
```

For the Docker environment, PostgreSQL should be accessed using the Compose service hostname, such as `db`, rather than `localhost`.

Use environment variables for secrets. Never commit real credentials.

Coordinate these details with the group leader:

- Backend container port: suggested `8080`.
- PostgreSQL service hostname.
- ML service hostname and port.
- Database environment variable names.
- Health-check endpoint.
- Frontend CORS or reverse-proxy configuration.

For a final deployment, coordinate a database migration strategy. Do not treat automatic schema updates as a substitute for proper migration management.

---

## 13. Testing Requirements

Write tests for:

- User registration.
- Duplicate email validation.
- Login.
- Password hashing.
- Role-based authorization.
- Book creation.
- Book updating.
- Book searching.
- Book deletion or archival.
- Borrowing an available book.
- Rejecting unavailable books.
- Returning a borrowed book.
- Preventing double returns.
- Preventing unauthorized access to other users' loans.
- ML-service integration and failure handling.

Also test the backend against PostgreSQL, not only an in-memory mock database.

---

## 14. GitHub Workflow

Create your own branch:

```bash
git checkout -b feature/backend
```

Use meaningful commits:

```bash
git add .
git commit -m "feat(backend): implement authentication"
git commit -m "feat(backend): implement book management APIs"
git commit -m "feat(backend): implement borrowing system"
git commit -m "feat(backend): integrate ML prediction service"
```

Push your branch:

```bash
git push origin feature/backend
```

Open a Pull Request into the agreed integration branch.

Coordinate API changes with the frontend and ML developers before merging.

Do not commit:
- `target/`
- Real `.env` files.
- Passwords or secrets.
- Local database files.

---

## 15. Instructions for Your AI Coding Agent

Give this entire document to your AI coding agent with the following prompt:

> You are the backend developer for the SmartLib project.
>
> Read this complete task guide before making any changes.
>
> First inspect the existing repository, Java version, Spring Boot version, Maven configuration, project structure, and shared API documentation.
>
> Implement the SmartLib backend in the `backend/` directory using Java and Spring Boot.
>
> Follow a clean layered architecture with controllers, services, repositories, entities, DTOs, security, configuration, and exception handling.
>
> Implement PostgreSQL persistence, authentication, role-based authorization, book CRUD operations, search and filtering, borrowing and returning workflows, and the ML-service HTTP integration.
>
> Follow the API contract agreed with the frontend developer. Do not silently invent or change endpoints or JSON fields.
>
> Coordinate the ML request and response schema with the ML developer.
>
> Implement secure password hashing, validation, transactions, and appropriate business rules.
>
> Handle unavailable ML service errors gracefully.
>
> Add tests for the important business logic and API operations.
>
> Prepare a backend Dockerfile and `.env.example`.
>
> Do not implement React frontend code, train the ML model, or edit the root docker-compose.yml. The group leader owns Docker Compose and overall integration.
>
> Do not hardcode credentials or commit secrets.
>
> Run tests and build the backend. Fix any errors you encounter.
>
> Finally, provide a detailed report containing:
> - Implemented features.
> - Database schema and relationships.
> - API endpoints with request and response examples.
> - Authentication and authorization design.
> - ML integration details.
> - Tests and build results.
> - Docker configuration requirements.
> - Remaining issues and integration blockers.
>
> Do not claim that a feature or test works unless you have actually verified it.

---

## 16. Final Deliverables

Before declaring your work complete, submit:

1. Complete Spring Boot source code.
2. PostgreSQL database integration.
3. REST API documentation.
4. Backend Dockerfile.
5. `.env.example`.
6. Unit and integration tests.
7. Database schema or ER diagram.
8. Screenshots or API testing evidence.
9. Your individual technical report explaining your backend contribution.

**Important:** Your responsibility is the backend. You must understand the entire API flow and be able to explain how the frontend, PostgreSQL database, and ML service communicate.
