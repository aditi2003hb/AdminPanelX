from sqlalchemy.orm import Session
from sqlalchemy import and_
from uuid import uuid4
from app.models import Admin, User, UserRecord
from app.schemas import AdminCreate, UserCreate, UserUpdate, UserRecordCreate, UserRecordUpdate
from datetime import datetime

# Admin CRUD
def create_admin(db: Session, admin: AdminCreate):
    db_admin = Admin(name=admin.name, uuid=str(uuid4()))
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

def get_admin_by_name(db: Session, name: str):
    return db.query(Admin).filter(Admin.name == name).first()

def get_admin_by_uuid(db: Session, uuid: str):  # Added this function
    return db.query(Admin).filter(Admin.uuid == uuid).first()

# User CRUD
def create_user(db: Session, user: UserCreate, admin_id: int):
    db_user = User(
        first_name=user.first_name,
        last_name=user.last_name,
        mobile=user.mobile,
        location=user.location,
        admin_id=admin_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_users_by_admin(db: Session, admin_id: int):
    return db.query(User).filter(User.admin_id == admin_id).all()

def get_user_by_id(db: Session, user_id: int, admin_id: int):
    return db.query(User).filter(and_(User.id == user_id, User.admin_id == admin_id)).first()

def update_user(db: Session, user_id: int, admin_id: int, user_update: UserUpdate):
    db_user = get_user_by_id(db, user_id, admin_id)
    if not db_user:
        return None
    
    update_data = user_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
    
    db_user.updated_date = datetime.now()
    db.commit()
    db.refresh(db_user)
    return db_user

def enable_user(db: Session, user_id: int, admin_id: int):
    db_user = get_user_by_id(db, user_id, admin_id)
    if not db_user:
        return None
    
    db_user.is_active = True
    db_user.updated_date = datetime.now()
    db.commit()
    db.refresh(db_user)
    return db_user

def disable_user(db: Session, user_id: int, admin_id: int):
    db_user = get_user_by_id(db, user_id, admin_id)
    if not db_user:
        return None
    
    db_user.is_active = False
    db_user.updated_date = datetime.now()
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_names_by_admin(db: Session, admin_id: int):
    users = db.query(User).filter(User.admin_id == admin_id).all()
    return [{"id": user.id, "name": f"{user.first_name} {user.last_name}"} for user in users]

def create_user_record(db: Session, record: UserRecordCreate, user_id: int):
    try:
        # Calculate tax (10% of weight * quantity)
        tax = 0.1 * record.weight * record.quantity
        
        db_record = UserRecord(
            product_type=record.product_type,
            quantity=record.quantity,
            weight=record.weight,
            tax=tax,
            user_id=user_id
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        return db_record
    except Exception as e:
        print(f"Error in create_user_record: {str(e)}")
        raise

def get_records_by_user(db: Session, user_id: int, admin_id: int):
    # Verify user belongs to admin
    user = get_user_by_id(db, user_id, admin_id)
    if not user:
        return None
    
    return db.query(UserRecord).filter(UserRecord.user_id == user_id).all()

def get_record_by_id(db: Session, record_id: int, user_id: int, admin_id: int):
    # Verify user belongs to admin
    user = get_user_by_id(db, user_id, admin_id)
    if not user:
        return None
    
    return db.query(UserRecord).filter(
        and_(UserRecord.id == record_id, UserRecord.user_id == user_id)
    ).first()

def update_user_record(db: Session, record_id: int, user_id: int, admin_id: int, record_update: UserRecordUpdate):
    db_record = get_record_by_id(db, record_id, user_id, admin_id)
    if not db_record:
        return None
    
    update_data = record_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_record, key, value)
    
    # Recalculate tax if quantity or weight changed
    if 'quantity' in update_data or 'weight' in update_data:
        db_record.tax = 0.1 * db_record.weight * db_record.quantity
    
    db.commit()
    db.refresh(db_record)
    return db_record