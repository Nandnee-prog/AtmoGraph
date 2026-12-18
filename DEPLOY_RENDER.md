# AtmoGraph — Render Deployment

## Architecture
- Backend: FastAPI, deployed from `Dockerfile.backend` as a Render Docker Web Service.
- Frontend: React + Vite, deployed as a Render Static Site.
- API predictions use the existing `backend/models/precomputed_predictions.npz`.
- Graph data uses `data/processed/nodes_clean.csv` and `edges_clean.csv`.
- Dataset and predictions are synthetic/simulated; this is an academic MVP, not a production forecasting service.

## Before deployment
1. Commit and push this branch (`feature/gnn-training`) to GitHub.
2. In Render, choose **New → Blueprint**, connect the GitHub repository, and select this branch.
3. Render reads `render.yaml` and creates the API and frontend services.

## Required environment variables
The Blueprint intentionally asks you to enter these values (`sync: false`) because the final Render URLs are assigned when services are created.

1. `CORS_ORIGINS` on **atmograph-api**: enter the exact frontend origin, for example `https://atmograph-frontend.onrender.com` (no trailing slash).
2. `VITE_API_URL` on **atmograph-frontend**: enter the backend base URL, for example `https://atmograph-api.onrender.com` (no trailing slash).

Use the actual URLs shown in your Render dashboard if Render assigns a different hostname. Save the variables and trigger a redeploy of both services after setting them. `VITE_API_URL` is baked into the frontend at build time, so changing it requires a frontend redeploy.

## Verify deployment
- Open `https://YOUR-BACKEND-URL/health`; expect JSON with `status: ok` and `data_label: SYNTHETIC / SIMULATED`.
- Open `https://YOUR-BACKEND-URL/docs`; FastAPI Swagger UI should load.
- Open the frontend URL; the dashboard should load its nodes and edges.
- Test the Supply Network and Disruption Analysis tabs.

## Local development remains unchanged
- Backend: from repository root, run `uvicorn backend.app.main:app --reload --port 8000`.
- Frontend: from `frontend`, run `npm run dev`.
- When `VITE_API_URL` is unset, frontend requests remain relative and use the existing Vite proxy.

## Notes
- Local Docker Desktop is not required for Render to build the Docker image.
- Render free services may sleep when idle; the first request after inactivity can take longer.
- Do not commit `.env` files or secrets.
