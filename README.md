# Cadence

Cadence turns meeting transcripts or recordings into structured meeting minutes and reviewable action items. The frontend is React/Vite; the backend is FastAPI. Groq Whisper transcribes audio and video, and Gemini analyzes the transcript.

## Local setup

Install Python 3.13 or a supported earlier version, Node.js/npm, and FFmpeg on your `PATH`. Cadence uses a PostgreSQL database and private Supabase Storage for recordings.

1. Copy `backend/.env.example` to `backend/.env`. Enter your own database, Supabase, Gemini, Groq, Google web client, and JWT values. Keep this file private.
2. In `backend`, install dependencies with `python -m pip install -r requirements.txt` and run `uvicorn main:app --reload --port 8000`.
3. In a second terminal, run `npm ci` and `npm run dev` from `frontend`. Open the URL Vite prints, normally `http://localhost:5173`.

The backend creates or updates its tables when it starts. Existing meeting data is retained. FFmpeg is needed when an uploaded recording requires conversion or chunking. Text and text-based PDF uploads do not use Groq; scanned PDFs need OCR before upload.

## Configuration

The frontend reads `VITE_API_URL` from `frontend/.env` locally or from Vercel's environment variables when deployed. Without it, requests go to the frontend's own origin and login will fail. For a different frontend origin, set comma-separated `CORS_ORIGINS` in `backend/.env`. Restart the affected server after changing its environment file. API keys and Supabase service credentials belong only in `backend/.env`.

## Vercel CI deployment

The GitHub Actions workflow at `.github/workflows/vercel.yml` tests and builds the frontend on pull requests and pushes. After those checks pass on a push, it builds with the selected Vercel environment and deploys the prebuilt output. Pushes to `main` deploy to production; other branches deploy previews. `frontend/vercel.json` disables Vercel's separate automatic Git deployment so it cannot deploy before the checks finish.

Before pushing this workflow:

1. In the Vercel project, set **Root Directory** to `frontend`. Keep `VITE_API_URL` set to the public backend URL in both Production and Preview environments. Vite includes this URL in the browser build, so it must not contain secrets.
2. In GitHub repository **Settings → Environments**, create `production` and `preview`. Restrict `production` to the `main` branch. Add `VERCEL_TOKEN`, `VERCEL_ORG_ID`, and `VERCEL_PROJECT_ID` as secrets in both environments. Create a project-scoped token in Vercel. The organization and project IDs are available in `.vercel/project.json` after linking the project with the Vercel CLI.
3. Push a non-`main` branch first and check its preview deployment in the GitHub Actions run. Merge to `main` to deploy production after checks pass.

The workflow only deploys the frontend. The backend must be running separately, and its CORS settings must allow the Vercel origin.

## Checks

- Backend: from `backend`, run `python -m unittest discover -s tests`.
- Frontend: from `frontend`, run `npm test` and `npm run build`.

`cadencedata/`, `.tmp/`, the local `ffmpeg/` bundle, environment files, generated output, and installed dependencies are ignored by the root `.gitignore`. Share only your own credentials through a private channel; recipients should create their own `.env` files.
