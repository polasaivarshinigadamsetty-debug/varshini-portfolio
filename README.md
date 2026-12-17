# Personal Portfolio

A FastAPI portfolio with a responsive, warm brown-and-cream design inspired by the Canva portfolio reference, plus a password-protected local admin editor.

## Run locally

1. Install Python 3.10 or newer.
2. In a terminal in this folder, run `python -m venv .venv` then activate it.
3. Install dependencies: `python -m pip install -r requirements.txt`
4. Start the app: `uvicorn app.main:app --reload`
5. Visit `http://127.0.0.1:8000` for the portfolio and `http://127.0.0.1:8000/admin` to sign in before editing.

The starter sign-in is username `admin` and password `ChangeMe123!`. Change these before sharing or hosting the site by setting `PORTFOLIO_ADMIN_USER` and `PORTFOLIO_ADMIN_PASSWORD` in the terminal before starting the server. Keep this development app on your own computer; it is not configured for public hosting. A signing key is created automatically in `app/session_secret.key`; edits are saved in `app/portfolio.json`.

## Personalize

Change your name, skills, and contact details on `/admin`. WhatsApp accepts a country code and number; Instagram accepts a username. Contact links are hidden until entered.
