from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from passlib.context import CryptContext

from app.services.order_service import create_order
from app.database.db import engine, SessionLocal
from app.database.models import Base, User

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AetherFlow | Binance Futures Dashboard")

templates = Jinja2Templates(directory="templates")

# 🔹 SWITCHED TO ARGON2: 
# This avoids the "ValueError: password cannot be longer than 72 bytes" 
# and doesn't require Microsoft Visual C++ Build Tools.
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# ----------------------------
# Root → redirect to login
# ----------------------------
@app.get("/")
async def root():
    return RedirectResponse("/login")

# ----------------------------
# Signup Page
# ----------------------------
@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    return templates.TemplateResponse(
        "signup.html",
        {"request": request}
    )

# ----------------------------
# Signup Logic
# ----------------------------
@app.post("/signup")
async def signup(request: Request,
                 email: str = Form(...),
                 password: str = Form(...)):

    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.email == email).first()

        if existing_user:
            return templates.TemplateResponse(
                "signup.html",
                {
                    "request": request,
                    "error": "Email already registered"
                }
            )

        # Hash the password directly using Argon2
        hashed_password = pwd_context.hash(password)

        new_user = User(
            email=email,
            password=hashed_password
        )

        db.add(new_user)
        db.commit()

        return RedirectResponse("/login", status_code=303)

    finally:
        db.close()

# ----------------------------
# Login Page
# ----------------------------
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(
        "login.html",
        {"request": request}
    )

# ----------------------------
# Login Logic
# ----------------------------
@app.post("/login")
async def login(request: Request,
                email: str = Form(...),
                password: str = Form(...)):

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()

        # Argon2 verify handles the salt and hash comparison automatically
        if user and pwd_context.verify(password, user.password):
            return RedirectResponse("/dashboard", status_code=303)

        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": "Invalid email or password"
            }
        )

    finally:
        db.close()

# ----------------------------
# Dashboard
# ----------------------------
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

# ----------------------------
# Place Order
# ----------------------------
@app.post("/order", response_class=HTMLResponse)
async def place_order(
        request: Request,
        symbol: str = Form(...),
        side: str = Form(...),
        order_type: str = Form(...),
        quantity: float = Form(...),
        price: float = Form(None)
):

    try:
        response = await create_order(
            symbol,
            side,
            order_type,
            quantity,
            price
        )

        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "result": response
            }
        )

    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": str(e)
            }
        )