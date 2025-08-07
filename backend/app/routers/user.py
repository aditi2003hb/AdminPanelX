from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import (
    create_user, get_users_by_admin, get_user_by_id, update_user,
    enable_user, disable_user, get_user_names_by_admin
)
from app.schemas import UserCreate, UserUpdate, UserResponse
from app.dependencies import get_current_admin

router = APIRouter()

@router.post("/admin/{admin_uuid}/add_user", response_model=UserResponse)
def add_user(
    admin_uuid: str, 
    user: UserCreate, 
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to add users for this admin"
        )
    
    return create_user(db, user, current_admin.id)

@router.get("/admin/{admin_uuid}/users", response_model=list[UserResponse])
def get_users(
    admin_uuid: str,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view users for this admin"
        )
    
    users = get_users_by_admin(db, current_admin.id)
    return users

@router.put("/admin/{admin_uuid}/user/{user_id}/enable", response_model=UserResponse)
def enable_user_endpoint(
    admin_uuid: str,
    user_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify users for this admin"
        )
    
    user = enable_user(db, user_id, current_admin.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user

@router.put("/admin/{admin_uuid}/user/{user_id}/disable", response_model=UserResponse)
def disable_user_endpoint(
    admin_uuid: str,
    user_id: int,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify users for this admin"
        )
    
    user = disable_user(db, user_id, current_admin.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user

@router.get("/admin/{admin_uuid}/user_panel_names")
def get_user_panel_names(
    admin_uuid: str,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view users for this admin"
        )
    
    return get_user_names_by_admin(db, current_admin.id)