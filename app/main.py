from pathlib import Path
import json
import hashlib
import hmac
import os
import secrets
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "portfolio.json"
SECRET_FILE = ROOT / "session_secret.key"
if not SECRET_FILE.exists():
    SECRET_FILE.write_text(secrets.token_urlsafe(48), encoding="utf-8")
ADMIN_USERNAME = os.getenv("PORTFOLIO_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("PORTFOLIO_ADMIN_PASSWORD", "ChangeMe123!")
app = FastAPI(title="Personal Portfolio")
SESSION_SECRET = SECRET_FILE.read_text(encoding="utf-8").strip().encode("utf-8")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
templates = Jinja2Templates(directory=ROOT / "templates")

def is_admin_authenticated(request: Request) -> bool:
    supplied = request.cookies.get("portfolio_admin", "")
    expected = hmac.new(SESSION_SECRET, b"portfolio-admin", hashlib.sha256).hexdigest()
    return secrets.compare_digest(supplied, expected)

DEFAULT = {
    "name": "Your Name", "role": "B.Tech Student · Aspiring Developer",
    "tagline": "Curious by nature. Building my path, one project at a time.",
    "about": "I’m a third-year B.Tech student (2024–2028), exploring technology and learning by making things. Outside my studies, I enjoy editing as a personal creative hobby.",
    "degree": "B.Tech · 2024–2028 · Currently in 3rd year",
    "school": "Sri Chaitanya High School · Classes 5–10 · Completed 2022",
    "intermediate": "Narayana, Proddatur · 2022–2024",
    "skills": "Currently learning and growing — add your skills here as you discover them.",
    "languages": "English, Telugu", "certifications": "None yet — currently pursuing my B.Tech degree.",
    "hobby": "Video and photo editing for personal happiness", "email": "", "whatsapp": "", "instagram": ""
}

def load_data():
    if not DATA_FILE.exists():
        DATA_FILE.write_text(json.dumps(DEFAULT, indent=2), encoding="utf-8")
    try:
        return {**DEFAULT, **json.loads(DATA_FILE.read_text(encoding="utf-8"))}
    except (json.JSONDecodeError, OSError):
        return DEFAULT.copy()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"p": load_data()})

@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request):
    if not is_admin_authenticated(request):
        return templates.TemplateResponse(request=request, name="login.html", context={"error": request.query_params.get("error") == "1"})
    return templates.TemplateResponse(request=request, name="admin.html", context={"p": load_data(), "saved": request.query_params.get("saved") == "1"})

@app.post("/admin/login")
async def admin_login(request: Request):
    form = await request.form()
    username = str(form.get("username", ""))
    password = str(form.get("password", ""))
    valid_user = secrets.compare_digest(username, ADMIN_USERNAME)
    valid_password = secrets.compare_digest(password, ADMIN_PASSWORD)
    if valid_user and valid_password:
        response = RedirectResponse("/admin", status_code=303)
        token = hmac.new(SESSION_SECRET, b"portfolio-admin", hashlib.sha256).hexdigest()
        response.set_cookie("portfolio_admin", token, max_age=1209600, httponly=True, samesite="lax", path="/admin")
        return response
    return RedirectResponse("/admin?error=1", status_code=303)

@app.post("/admin")
async def save_admin(request: Request):
    if not is_admin_authenticated(request):
        return RedirectResponse("/admin", status_code=303)
    form = await request.form()
    data = {key: str(form.get(key, "")).strip() for key in DEFAULT}
    DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return RedirectResponse("/admin?saved=1", status_code=303)

@app.post("/admin/logout")
async def admin_logout(request: Request):
    response = RedirectResponse("/admin", status_code=303)
    response.delete_cookie("portfolio_admin", path="/admin")
    return response
