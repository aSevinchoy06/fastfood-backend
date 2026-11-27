
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
import models

from routers import categories, products, orders


# =====================================
# FASTFOOD API
# =====================================

app = FastAPI(
    title="FastFood API",
    description="FastFood online ordering API",
    version="1.0.0"
)


# =====================================
# FRONTEND CORS
# =====================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://coruscating-cannoli-7465d2.netlify.app",
        "https://leafy-blancmange-a9403c.netlify.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================
# DATABASE
# =====================================

Base.metadata.create_all(bind=engine)


# =====================================
# ROUTERS
# =====================================

app.include_router(categories.router)
app.include_router(products.router)
app.include_router(orders.router)


# =====================================
# HOME
# =====================================

@app.get("/")
def home():
    return {
        "status": "success",
        "message": "FastFood API is running"
    }


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "message": "Server ishlayapti"
    }
