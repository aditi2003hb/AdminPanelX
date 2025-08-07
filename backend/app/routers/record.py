from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud import (
    create_user_record, get_records_by_user, get_record_by_id, update_user_record
)
from app.schemas import UserRecordCreate, UserRecordUpdate, UserRecordResponse
from app.dependencies import get_current_admin
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/admin/{admin_uuid}/user/{user_id}/add_record", response_model=UserRecordResponse)
def add_user_record(
    admin_uuid: str,
    user_id: int,
    record: UserRecordCreate,
    db: Session = Depends(get_db),
    current_admin = Depends(get_current_admin)
):
    try:
        logger.info(f"Adding record for user {user_id} by admin {admin_uuid}")
        logger.info(f"Record data: {record}")
        
        # Verify admin UUID matches current admin
        if current_admin.uuid != admin_uuid:
            logger.error(f"Admin UUID mismatch: {current_admin.uuid} != {admin_uuid}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to add records for this admin"
            )
        
        db_record = create_user_record(db, record, user_id)
        if not db_record:
            logger.error(f"Failed to create record for user {user_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        logger.info(f"Successfully created record: {db_record}")
        return db_record
    except Exception as e:
        logger.error(f"Error adding record: {str(e)}")
        raise
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view records for this admin"
        )
    
    records = get_records_by_user(db, user_id, current_admin.id)
    if records is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return records

@router.get("/admin/{admin_uuid}/user/{user_id}/record/{record_id}", response_model=UserRecordResponse)
def get_user_record(
    admin_uuid: str,
    user_id: int,
    record_id: int,
    db: Session = Depends(get_db),  # Now properly imported
    current_admin = Depends(get_current_admin)
):
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view records for this admin"
        )
    
    record = get_record_by_id(db, record_id, user_id, current_admin.id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )
    
    return record

@router.put("/admin/{admin_uuid}/user/{user_id}/record/{record_id}/update", response_model=UserRecordResponse)
def update_user_record_endpoint(
    admin_uuid: str,
    user_id: int,
    record_id: int,
    record_update: UserRecordUpdate,
    db: Session = Depends(get_db),  # Now properly imported
    current_admin = Depends(get_current_admin)
):
    # Verify admin UUID matches current admin
    if current_admin.uuid != admin_uuid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update records for this admin"
        )
    
    record = update_user_record(db, record_id, user_id, current_admin.id, record_update)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Record not found"
        )
    
    return record