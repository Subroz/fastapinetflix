# Netflix Code Fetcher - FastAPI Backend

## Setup

1. **Gmail App Password**: Go to Google Account → Security → 2-Step Verification → App passwords → Generate one for "Mail".

2. **Environment Variables**:
   ```
   GMAIL_EMAIL=your-email@gmail.com
   GMAIL_APP_PASSWORD=your-app-password
   ```

3. **Run locally**:
   ```bash
   pip install -r requirements.txt
   uvicorn main:app --reload --port 10000
   ```

4. **Deploy to Render**: Push to GitHub, create a new Web Service, and set the env vars. The `render.yaml` is included.

## API Endpoints

| Endpoint | Params | Returns |
|---|---|---|
| `GET /api/latest-code` | `type=household\|signin` | `{ success, message, code }` |
| `GET /api/latest-link` | `type=household\|reset` | `{ success, message, link }` |
