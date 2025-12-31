from sqlalchemy.orm import Session

from models import User, Role, School

def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter(User.user_id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_role_name(db: Session, role_id: int):
    return db.query(Role).filter(Role.role_id == role_id).first().role

def get_pending_school_admins(db: Session):
    pending_school_admins_details = []
    
    pending_school_admins = db.query(
        User, School
    ).join(
        School, User.school_id == School.school_id
    ).filter(
        # role_id of 2 = school_administrator
        # checking for role_id too because maybe in future other accounts can be disabled
        (User.role_id == 2) & (User.active == None)
    ).all()

    for user, school in pending_school_admins:
        pending_school_admins_details.append({
            "user_id": user.user_id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "school_name": school.school_name,
            "school_street": school.school_street,
            "school_town": school.school_town,
            "school_post_code": school.school_post_code
        })
    
    return pending_school_admins_details

def set_active(db: Session, user_id: int, active: bool):
    user = get_user_by_id(db, user_id)
    user.active = active
    db.commit()
    db.refresh(user)
    return user
    