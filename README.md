# AI Smart Analysis Dashboard

A learning/demo full-stack application built with **React (Vite), Flask and MongoDB**.

## Current features

- Dashboard with total prediction count, average demo score, latest activity, and charts.
- Text sentiment demo with typed input and browser speech-to-text where supported.
- Image colour-analysis demo for JPEG/PNG uploads.
- Prediction history with deletion.
- MongoDB persistence with an in-memory fallback when MongoDB is unavailable.
- Flask health endpoint and Docker Compose configuration.

## Important model limitations

This repository currently contains demonstration algorithms, not trained production AI models:

- **Sentiment:** a small rule-based word-list heuristic with basic negation handling. Its score is not a calibrated probability and should not be treated as an ML model's confidence.
- **Image:** calculates average RGB channel values and reports the dominant colour channel. It does not recognize objects, people, scenes, or image contents.

The interface and API label these as demos to avoid presenting heuristic output as validated AI predictions. A future ML upgrade should use a documented labelled dataset, train/validation/test splits, suitable metrics, and a saved model artifact.

## Requirements

- Python 3.10+
- Node.js 18+
- MongoDB (optional for local demo; in-memory storage is used if MongoDB is unavailable)

## Run locally on Windows

### 1. Backend

Open PowerShell:

```powershell
cd "$HOME\OneDrive\Desktop\AI-Powered-Smart-Analysis-Dashboard\backend"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m flask --app app run --debug --port 5000
```

Keep this terminal open. Check the API at http://127.0.0.1:5000/api/health.

### 2. Frontend

Open a second PowerShell terminal:

```powershell
cd "$HOME\OneDrive\Desktop\AI-Powered-Smart-Analysis-Dashboard\frontend"
npm.cmd install
npm.cmd run dev
```

Open http://localhost:5173.

If PowerShell blocks `npm.ps1`, use `npm.cmd` as shown above.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | API and database status |
| POST | `/api/sentiment` | Analyze text (maximum 5,000 characters) |
| POST | `/api/classify` | Analyze JPEG/PNG dominant colour (maximum 5 MB) |
| GET | `/api/predictions` | List saved demo predictions |
| DELETE | `/api/predictions/<id>` | Delete a saved prediction |
| GET | `/api/stats` | Dashboard summary metrics |

## Docker

```bash
docker compose up --build
```

## Deployment notes

The local defaults are for development. Before public deployment, configure production CORS origins, use a production WSGI server, secure database credentials, and set the frontend `VITE_API_URL` to the deployed API URL.

## Author

Abbati Vinay Reddy — https://github.com/abbativinayreddy-design
