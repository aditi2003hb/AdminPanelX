from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import create_admin, get_admin_by_name, get_admin_by_uuid  # Added get_admin_by_uuid import
from app.schemas import AdminCreate, AdminLogin, AdminResponse
from app.dependencies import get_current_admin

router = APIRouter()

@router.post("/register_admin", response_model=AdminResponse)
def register_admin(admin: AdminCreate, db: Session = Depends(get_db)):
    # Check if admin already exists
    db_admin = get_admin_by_name(db, admin.name)
    if db_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin already registered"
        )
    
    return create_admin(db, admin)

@router.post("/login_admin", response_model=AdminResponse)
def login_admin(admin: AdminLogin, db: Session = Depends(get_db)):
    db_admin = get_admin_by_name(db, admin.name)
    if not db_admin or db_admin.uuid != admin.uuid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin credentials"
        )
    
    return db_admin

@router.get("/dashboard/{admin_uuid}", response_model=AdminResponse)
def get_dashboard(admin_uuid: str, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(db, admin_uuid)  # Now properly imported
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin not found"
        )
    
    return admin