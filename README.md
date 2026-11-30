# AI Smart Analysis Dashboard

Full-stack project: **React (Vite) + Flask + MongoDB**.

## Features
- Dashboard: stat cards, confidence line chart, class-distribution bar chart (Chart.js)
- Sentiment analysis (text + browser speech input)
- Image classification upload (JPEG/PNG validated with Pillow)
- History page with MongoDB-backed records (read + delete)
- Docker support for the backend + MongoDB

## Architecture
Browser -> React -> Flask REST API -> MongoDB (PyMongo)

## API Endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Server status |
| POST | /api/sentiment | `{text}` -> label + score |
| POST | /api/classify | multipart `image` -> label + confidence |
| GET | /api/predictions | List saved predictions |
| DELETE | /api/predictions/<id> | Delete a record |
| GET | /api/stats | Dashboard metrics |

## Run locally
### Backend
```
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env        # (cp on macOS/Linux)
flask --app app run --debug --port 5000
```
If MongoDB is not running the API automatically uses in-memory storage.

### Frontend
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

### Docker
```
docker compose up --build
```

## Deployment
Frontend on Vercel (set `VITE_API_URL`), backend on Render, database on MongoDB Atlas.

## Author
Abbati Vinay Reddy - https://github.com/abbativinayreddy-design
