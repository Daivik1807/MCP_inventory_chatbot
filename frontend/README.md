# Inventory Chatbot – React frontend

Light-theme, full-page chat UI. Uses the Django backend API for inventory (MCP) queries.

## Run locally

1. **Backend (Django)** – from project root:
   ```bash
   cd c:\Project\mcp_inventory_chatbot
   .venv\Scripts\activate
   pip install -r requirements.txt
   python manage.py runserver
   ```
   API: `http://localhost:8000/chat`

2. **Frontend (React)** – in another terminal:
   ```bash
   cd c:\Project\mcp_inventory_chatbot\frontend
   npm install
   npm run dev
   ```
   App: **http://localhost:5173**

Vite proxies `/api/*` to Django, so the app calls `POST /api/chat` and gets the response from your backend (which uses MCP on the database).

## Without proxy (e.g. Django on another host/port)

Set the API base URL when starting the dev server:
```bash
VITE_API_URL=http://localhost:8000 npm run dev
```
The app will then call `http://localhost:8000/chat` directly (CORS must be enabled on Django).

## Build for production

```bash
npm run build
```
Output is in `frontend/dist/`. Serve it with any static host or point Django’s static/root at it if you want a single deployment.
