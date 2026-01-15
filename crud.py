from sqlalchemy.orm import Session
from sqlalchemy import func

from models import User, Role, School, Class, ClassStudent, ClassTeacher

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
    
def search_classes(
    db: Session, 
    user_id: int, 
    q: str | None,
    limit: int,
    offset: int
):
    """
    Return all classes (with pagination) where the query (case-insensitive) is contained 
    in a class name or class code only for the classes the user created
    """
    classes_info = []
    
    # Retrieve all classes created by the user
    query = db.query(Class).filter(Class.created_by_id == user_id)

    # If search query provided, search (case-insensitive) for all class names or class codes 
    # containing query values
    if q:
        query = query.filter(
            (
                (Class.class_name.ilike(f"%{q}%")) |
                (Class.class_code.ilike(f"%{q}%"))
            ) 
        )
        
    total_results_count = query.count()
    
    # Pagination: Display the first <limit> results from the <offset> record
    classes = query.offset(offset).limit(limit).all()

    page_total_results_count = len(classes)

    for class_ in classes:
        class_info = {
            "class_id": class_.class_id,
            "class_name": class_.class_name,
            "class_code": class_.class_code,
            "school_id": class_.school_id,
            "created_by_id": class_.created_by_id,
            "is_home_school_class": class_.is_home_school_class,
            "invite_code": class_.invite_code
        }

        # Count the number of teachers and students and add to the class_info dictionary
        class_info["teacher_count"] = db.query(ClassTeacher).filter(ClassTeacher.class_id == class_.class_id).count()
        class_info["student_count"] = db.query(ClassStudent).filter(ClassStudent.class_id == class_.class_id).count()

        classes_info.append(class_info)
    
    return {
        "total_results_count": total_results_count,
        "page_total_results_count": page_total_results_count,
        "limit": limit,
        "offset": offset,
        "classes": classes_info
    }

def search_accounts(
    db: Session, 
    user_id: int, 
    q: str | None,
    limit: int,
    offset: int
):
    """
    Return all accounts (with pagination) where the query (case-insensitive) is contained 
    in their name (first name + last name) or email only for the school the user is associated with
    """
    accounts_info = []
    
    # Get school_id of school administrator account logged in
    current_user_school_id = db.query(User).filter(User.user_id == user_id).first().school_id

    # Retrieve all accounts associated with the school, excluding the school administrator account
    query = db.query(User).filter((User.school_id == current_user_school_id) & (User.user_id != user_id))

    # If search query provided, search (case-insensitive) for all names (first name + last name) or emails containing query values
    if q:
        query = query.filter(
            (
                # func.concat() results in "first_name last_name" because of the space (" ")
                (func.concat(User.first_name, " ", User.last_name).ilike(f"%{q}%")) |
                (User.email.ilike(f"%{q}%"))
            ) 
        )
        
    total_results_count = query.count()
    
    # Pagination: Display the first <limit> results from the <offset> record
    users = query.offset(offset).limit(limit).all()

    page_total_results_count = len(users)

    for user in users:
        classes_info = []

        user_role = get_role_name(db, user.role_id)
        user_id = user.user_id
        
        # Useful for handling errors with user roles
        if user_role != "state_school_teacher" or user_role != "state_school_student":
            role = "Unknown"
        if user_role == "state_school_teacher" or user_role == "state_school_student":
            if user_role == "state_school_teacher":
                role = "Teacher"
                # Get all classes the teacher is in
                classes = (
                    db.query(Class)
                    .join(ClassTeacher, Class.class_id == ClassTeacher.class_id)
                    .filter(ClassTeacher.teacher_id == user_id)
                    .all()
                )
            else:
                role = "Student"
                # Get all classes the student is in
                classes = (
                    db.query(Class)
                    .join(ClassStudent, Class.class_id == ClassStudent.class_id)
                    .filter(ClassStudent.student_id == user_id)
                    .all()
                )

            for class_ in classes:
                class_info = {
                    "class_id": class_.class_id,
                    "class_name": class_.class_name,
                    "class_code": class_.class_code
                    # add more key-value pairs if necessary
                }

                classes_info.append(class_info)

        user_info = {
            "user_id": user.user_id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "role": role,
            "active": user.active,
            "classes": classes_info
        }

        accounts_info.append(user_info)
    
    return {
        "total_results_count": total_results_count,
        "page_total_results_count": page_total_results_count,
        "limit": limit,
        "offset": offset,
        "accounts": accounts_info
    }