from sqlalchemy.orm import Session

from models import User, Role

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.user_id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_role_name(db: Session, role_id: int):
    return db.query(Role).filter(Role.role_id == role_id).first().role