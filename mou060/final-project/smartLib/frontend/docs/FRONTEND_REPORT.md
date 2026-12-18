# SmartLib Frontend Technical Report

## Implemented

- Responsive React and TypeScript application
- JWT login, registration, session restoration and protected routes
- Normal-user home, catalogue, search, genre filtering, availability filtering, book details and borrowing
- Active-loan and complete borrowing-history views
- Administrator dashboard, book management, create/edit forms, archive/restore, loan management and user list
- Backend genre-prediction integration with manual fallback
- Loading, empty, validation and API error states
- Nginx reverse proxy and production Docker support

## Architecture

The application separates pages, reusable components, API modules, types and authentication context. Axios communication is centralized in `src/api/client.ts`; UI components do not construct backend URLs.

## Verification

- `npm test`: 1 test passed
- `npm run build`: passed, with production assets generated in `dist/`
- `npm run lint`: passed with non-blocking hook/fast-refresh warnings

## Integration requirements

The frontend assumes the backend contract documented in `backend/docs/API.md`. It requires the nginx Docker network service name `backend` or a valid `VITE_API_BASE_URL` for direct development. The root Docker Compose file remains owned by the integration team.
