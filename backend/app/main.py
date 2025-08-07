from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import traceback
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.database import engine, Base
from app.routers import admin, user, record

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AdminPanelX", description="Multi-Admin Platform")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get the absolute paths to static and templates directories
BASE_DIR = Path(__file__).parent.parent.parent
static_dir = BASE_DIR / "frontend" / "static"
templates_dir = BASE_DIR / "frontend" / "templates"

# Mount static files and templates
app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)

# Include routers
app.include_router(admin.router, prefix="/api", tags=["admin"])
app.include_router(user.router, prefix="/api", tags=["user"])
app.include_router(record.router, prefix="/api", tags=["record"])

# Exception handler with detailed logging
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Exception occurred: {str(exc)}")
    logger.error(traceback.format_exc())
    
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "detail": str(exc)},
    )

# Root endpoint
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Register page
@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

# Login page
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# Dashboard page
@app.get("/dashboard/{admin_uuid}", response_class=HTMLResponse)
async def dashboard_page(request: Request, admin_uuid: str):
    return templates.TemplateResponse("dashboard.html", {"request": request, "admin_uuid": admin_uuid})

# Add user page
@app.get("/add_user/{admin_uuid}", response_class=HTMLResponse)
async def add_user_page(request: Request, admin_uuid: str):
    return templates.TemplateResponse("add_user.html", {"request": request, "admin_uuid": admin_uuid})

# User records page
@app.get("/user_records/{admin_uuid}/{user_id}", response_class=HTMLResponse)
async def user_records_page(request: Request, admin_uuid: str, user_id: int):
    return templates.TemplateResponse("user_records.html", {"request": request, "admin_uuid": admin_uuid, "user_id": user_id})

# Update record page
@app.get("/update_record/{admin_uuid}/{user_id}/{record_id}", response_class=HTMLResponse)
async def update_record_page(request: Request, admin_uuid: str, user_id: int, record_id: int):
    return templates.TemplateResponse("update_record.html", {"request": request, "admin_uuid": admin_uuid, "user_id": user_id, "record_id": record_id})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)