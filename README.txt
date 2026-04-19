================================================
  WANDERWISE — AI Budget Travel Planner
================================================

TECH STACK:
  Backend:   Python Flask
  Database:  SQLite (local) / PostgreSQL (server)
  AI:        Groq API (FREE — llama-3.3-70b)
  Frontend:  HTML + CSS + JS (no framework)

================================================
  HOW TO RUN LOCALLY
================================================

Windows:
  run_local.bat

Mac / Linux:
  chmod +x run_local.sh && ./run_local.sh

Manual:
  pip install -r requirements.txt
  python app.py
  Visit: http://localhost:5000

================================================
  SETUP — GROQ API KEY (FREE)
================================================

1. Go to https://console.groq.com
2. Sign up (no credit card needed)
3. Create an API key
4. Add it to your .env file:

   Create a file called .env in the project root:
   GROQ_API_KEY=your-key-here
   SECRET_KEY=any-random-string

   OR directly in config.py:
   GROQ_API_KEY = 'your-key-here'

================================================
  FEATURES
================================================

  🗺️  AI Trip Itinerary Generator
      — Full day-by-day plan with budget breakdown
      — Restaurant picks, transport tips, hidden gems

  💰  Expense Tracker
      — Log expenses by category (food/stay/transport...)
      — Visual budget progress bar
      — See spending breakdown per category

  🎒  Smart Packing List Generator
      — Destination + month specific
      — What to pack, what to leave behind

  🔍  Destination Explorer
      — Budget guide for any city/country
      — Free activities, local food, scam alerts
      — 12 quick-explore popular destinations

  🤖  AI Travel Chat Assistant
      — Ask anything about budget travel
      — Context-aware (links to your trips)
      — 6 quick-prompt buttons

  💫  Travel Wishlist
      — Save dream destinations
      — Add notes on why you want to go

================================================
  DEPLOY TO RENDER
================================================

1. Push to GitHub (no API key in code — use .env)
2. Go to render.com → New Web Service
3. Connect your repo
4. Settings:
     Build Command:  pip install -r requirements.txt
     Start Command:  gunicorn "app:create_app()"
5. Environment Variables:
     GROQ_API_KEY  = your-groq-key
     SECRET_KEY    = any-random-string

================================================
  DEFAULT LOGIN (no default — register to start)
================================================

Visit /register to create your account.
No admin needed — everyone gets full features!
