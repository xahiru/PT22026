# SmartLib Frontend

React + TypeScript frontend for the SmartLib library management system.

## Local development

```powershell
npm install
copy .env.example .env
npm run dev
```

The Vite development server runs at `http://localhost:5173` and proxies `/api` to `http://localhost:8080`.

Set `VITE_API_BASE_URL=/api/v1` for nginx/Compose deployments or `http://localhost:8080/api/v1` for direct backend development.

## Scripts

```powershell
npm run dev
npm run build
npm test
npm run lint
```

## Docker

```powershell
docker build -t smartlib-frontend .
docker run --rm -p 3000:80 smartlib-frontend
```

The nginx configuration proxies `/api/` to the Docker Compose service `backend:8080`. Browser requests should use the frontend origin; the frontend does not call the ML service directly.
