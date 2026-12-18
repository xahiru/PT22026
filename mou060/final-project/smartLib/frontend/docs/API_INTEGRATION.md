# SmartLib Frontend API Integration

The frontend uses a dedicated Axios client in `src/api/` and the backend contract in `backend/docs/API.md`.

- Development proxy: `/api` -> `http://localhost:8080`
- Production proxy: `/api/` -> `http://backend:8080` through nginx
- Base URL: `VITE_API_BASE_URL`, default `/api/v1`
- Authentication: JWT stored locally and sent as `Authorization: Bearer <token>`

## Integrated endpoints

| Area | Endpoints |
|---|---|
| Authentication | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| Books | `GET /books`, `GET /books/{id}`, `GET /books/genres`, `POST /books`, `PUT /books/{id}`, `DELETE /books/{id}`, `PATCH /books/{id}/restore`, `POST /books/predict-genre` |
| Loans | `POST /loans`, `GET /loans/my`, `GET /loans`, `GET /loans/{id}`, `PATCH /loans/{id}/return` |
| Administration | `GET /dashboard/summary`, `GET /users` |

Requests and response models follow the Spring backend records. Backend-provided `ApiError` field errors and API availability errors are shown in the UI.
