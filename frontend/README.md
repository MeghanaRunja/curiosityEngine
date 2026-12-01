# Curiosity Engine Frontend

Vite + React + TypeScript frontend for the supplied FastAPI backend.

## Run
1. Start the backend from its `backend/` folder (`uvicorn app.main:app --reload`).
2. From this folder: `npm install` then `npm run dev`.
3. API defaults to `http://localhost:8000`. Override with `VITE_API_BASE_URL` in a `.env` file.

Explore can load existing discoveries and refresh a batch; clicking a discovery opens it and lets you branch. Connections can be generated from 2–6 selected discoveries. Saved items can be searched and removed.
