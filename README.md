# SafeX WhatsApp Support Bot

A WhatsApp customer-support chatbot for SafeX Solutions. Answers questions using
your FAQ sheet + website content (RAG with Gemini), and hands off to a human
support agent — with a real ticket — when it can't help.

## What's included

- **`app.py`** — Flask app entry point
- **`whatsapp/twilio_api.py`** — WhatsApp webhook (Twilio)
- **`chatbot/`** — RAG pipeline (FAISS + Gemini) that answers from your FAQ/website data
- **`database.py` / `repository.py`** — SQLite storage for users, message history, and tickets
- **`admin/`, `templates/admin/`, `static/`** — Admin dashboard for your support team
- **`data1/`** — Your FAQ spreadsheet and website content (source of truth for answers)
- **`vector_store/`** — Pre-built FAISS index (rebuilds automatically if deleted)

## What changed from the original version

1. Added a **SQLite database** — every conversation and support ticket is now saved.
2. Fixed **human handover** — it used to just swap in a generic message. Now it
   actually creates a ticket your team can see and resolve.
3. Added an **admin dashboard** (`/admin`) to view conversations and manage tickets.
4. Added **Twilio signature verification** — the webhook now rejects requests that
   didn't actually come from Twilio.
5. Added the missing `twilio` package to `requirements.txt` (it was only installed
   locally, not pinned — this alone could break a fresh deploy).
6. Added `gunicorn` + a `Procfile` for production serving (Flask's dev server isn't
   meant for production traffic).
7. Removed the `venv/` folder and `.env` from what gets shared/committed — see
   `.gitignore`.
8. Customers can now type **"agent"** / **"human"** / **"support"** to skip
   straight to a human, instead of waiting for the bot to fail first.

## Local setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your real values (your `GOOGLE_API_KEY`
is already set from your existing setup — just add the rest):

```bash
cp .env.example .env
```

Run it:

```bash
python app.py
```

Visit `http://localhost:5000/admin` and log in with the `ADMIN_USERNAME` /
`ADMIN_PASSWORD` from your `.env`.

## Deploying to Railway

1. Push this folder to a GitHub repo (`.env` and `venv/` are already git-ignored —
   never commit them).
2. On [railway.app](https://railway.app), create a **New Project → Deploy from GitHub repo**.
3. Add a **Volume** mounted at `/app` (or at least covering `safex.db` and
   `vector_store/`) so your database and vector index survive restarts/redeploys.
4. Under **Variables**, add everything from `.env.example` with your real values.
5. Railway auto-detects the `Procfile` and runs
   `gunicorn app:app --workers 2 --timeout 120`.
6. Once deployed, copy your Railway URL (e.g. `https://safex-bot.up.railway.app`).

## Connecting Twilio

1. In the [Twilio Console](https://console.twilio.com), go to
   **Messaging → Try it out → WhatsApp Sandbox** (or your approved WhatsApp
   Business sender if you're out of sandbox).
2. Set **"When a message comes in"** to:
   `https://<your-railway-url>/webhook` — method `POST`.
3. Send a test WhatsApp message to your Twilio number.

## Using the admin dashboard

- **Overview** — open tickets at a glance.
- **Tickets** — filter by open / in progress / resolved, update status, click a
  customer to read the full conversation before replying.
- **Conversations** — every customer who has messaged the bot, with full chat history.

Reply to customers directly from your WhatsApp Business app (Twilio Sandbox or
your connected number) — the dashboard is for visibility and tracking, not
sending messages yet. Let me know if you'd like a reply-from-dashboard feature
added later.

## Notes on the AI quota issue

The "tokens ran out" problem was your **Gemini API free-tier quota**, separate
from Twilio. Each message calls Gemini once. To avoid hitting limits:

- Check usage at [aistudio.google.com](https://aistudio.google.com) under your
  project's API quota.
- Upgrade to a paid Gemini tier if message volume is high.
- The FAQ-matching is already fairly cheap (small `k=3` retrieval), so the main
  lever is your billing tier, not the code.
