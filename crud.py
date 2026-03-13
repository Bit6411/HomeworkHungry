from datetime import date

from sqlalchemy.orm import Session
from sqlalchemy import func

from utils import create_invite_code

from models import (
    User, 
    Role, 
    School, 
    Class, 
    ClassStudent, 
    ClassTeacher, 
    Homework,
    HomeworkFile,
    HomeworkSubmission,
    HomeworkSubmissionFile
)

def get_user_by_id(db: Session, user_id: int):
    """Get the first user record using user id."""
    
    return db.query(User).filter(User.user_id == user_id).first()

def get_user_by_email(db: Session, email: str):
    """Get the first user record using email address."""
    
    return db.query(User).filter(User.email == email).first()

def get_role_name(db: Session, role_id: int):
    """Get corresponding role name for any role id."""
    
    return db.query(Role).filter(Role.role_id == role_id).first().role

def get_role_id(db: Session, role_name: str):
    """Get corresponding role id for any role name."""
    
    return db.query(Role).filter(Role.role == role_name).first().role_id

def get_homework_by_id(db: Session, homework_id: int):
    """Get corresponding homework record using homework_id."""

    return db.query(Homework).filter(Homework.homework_id == homework_id).first()

def role_name_exists(db: Session, role_name: str):
    """Check if a role name exists."""
    
    role_exists = db.query(Role).filter(Role.role == role_name).first()
    
    if role_exists:
        return True
    return False

def class_exists(db: Session, class_id: int):
    """Check if a class exists using "class_id"."""

    exists = db.query(Class).filter(Class.class_id == class_id).first()

    if exists:
        return True
    return False

def homework_exists(db: Session, homework_id: int):
    """Check if a homework exists using "homework_id"."""

    exists = db.query(Homework).filter(Homework.homework_id == homework_id).first()

    if exists:
        return True
    return False    

def teacher_in_class(db: Session, user_id: int, class_id: int):
    """Check if a teacher is in a class."""

    exists = db.query(ClassTeacher).filter(
        (ClassTeacher.teacher_id == user_id) & (ClassTeacher.class_id == class_id)
    ).first()

    if exists:
        return True
    return False

def student_in_class(db: Session, user_id: int, class_id: int):
    """Check if a student is in a class."""

    exists = db.query(ClassStudent).filter(
        (ClassStudent.student_id == user_id) & (ClassStudent.class_id == class_id)
    ).first()

    if exists:
        return True
    return False

def teacher_set_homework(db: Session, user_id: int, homework_id: int):
    """Check if a teacher set a specified homework."""

    exists = db.query(Homework).filter(
        (Homework.homework_id == homework_id) & (Homework.created_by_id == user_id)
    ).first()

    if exists:
        return True
    return False

def get_user_school_id(db: Session, user_id: int):
    """Get school_id of school administrator account (or in general, users) logged in."""
    
    return db.query(User).filter(User.user_id == user_id).first().school_id

def get_class_by_class_code_and_school_id(db: Session, class_code: str, school_id: int):
    """Get class by class_code (for example, to check for duplicate class codes)."""
    
    return db.query(Class).filter(
        (Class.class_code == class_code) & (Class.school_id == school_id)
    ).first()

def get_corresponding_class_for_homework(db: Session, homework_id: int):
    """Get the class record that a homework was created for."""

    return (
        db.query(Class)
        .join(Homework, Homework.class_id == Class.class_id)
        .filter(Homework.homework_id == homework_id)
        .first()
    )

def get_homeworks_for_teacher(db: Session, teacher_id: int, due_state: str):
    """Get homeworks a specific teacher created, filtered by when the homeworks are due."""

    # Ordered by latest due date first, given homeworks with the due state. If due dates collide, sort by more recently created (using its homework_id)
    if due_state == "upcoming":
        homework_matches_due_state = date.today() <= Homework.due_date
    elif due_state == "past":
        homework_matches_due_state = date.today() > Homework.due_date
    
    return (
        db.query(Homework)
        .join(ClassTeacher, ClassTeacher.class_id == Homework.class_id)
        .filter(
            (ClassTeacher.teacher_id == teacher_id) &
            (homework_matches_due_state)
        )
        .order_by(Homework.due_date.desc(), Homework.homework_id.desc())
        .all()
    )

def get_homeworks_for_student(db: Session, student_id: int, due_state: str):
    """Get homeworks a specific student has access to, filtered by when the homworks are due."""

    # Ordered by latest due date first, given homeworks with the due state. If due dates collide, sort by more recently created (using its homework_id)
    if due_state == "upcoming":
        homework_matches_due_state = date.today() <= Homework.due_date
    elif due_state == "past":
        homework_matches_due_state = date.today() > Homework.due_date
    # Cannot get "overdue" working, leaving it out for now
    # elif due_state == "overdue":
    #     homework_matches_due_state = (date.today() > Homework.due_date) & (HomeworkSubmission.submitted_by_student_id != student_id)
    
    return (
        db.query(Homework)
        .join(ClassStudent, ClassStudent.class_id == Homework.class_id)
        .filter(
            (ClassStudent.student_id == student_id) &
            (homework_matches_due_state)
        )
        .order_by(Homework.due_date.desc(), Homework.homework_id.desc())
        .all()
    )

def get_teacher_file_attachments_for_homework(db: Session, teacher_id: int, homework_id: int):
    """Get all file uploads a specific teacher made for a spcefiic homework."""

    return (
        db.query(HomeworkFile)
        .filter(
            (HomeworkFile.uploaded_by_teacher_id == teacher_id) &
            (HomeworkFile.homework_id == homework_id)
        )
        .all()
    )

def get_student_submissions_for_homework(db: Session, student_id: int, homework_id: int):
    """Get all NON-FILE homework submissions a specific student has made for a specific homework."""

    return (
        db.query(HomeworkSubmission)
        .filter(
            (HomeworkSubmission.submitted_by_student_id == student_id) &
            (HomeworkSubmission.homework_id == homework_id)
        )
        .all()
    )

def get_homework_file_by_file_uuid_and_homework_id(db: Session, file_uuid: str, homework_id: int):
    """Get homework file teacher uploaded with homework by UUID for a specific class."""

    return (
        db.query(HomeworkFile)
        .filter((HomeworkFile.file_uuid == file_uuid) & (HomeworkFile.homework_id == homework_id))
        .first()
    )

def get_pending_school_admins(db: Session):
    """Get all pending school administrators."""
    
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
    """Change active state of a user (currently for school administrator)."""
    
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
    in a class name or class code only for the classes the user created.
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
    in their name (first name + last name) or email only for the school the user is associated with.
    """
    
    accounts_info = []
    
    current_user_school_id = get_user_school_id(db, user_id)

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

def create_class(
    db: Session, 
    user_id: int,
    class_name: str, 
    class_code: str
):
    """Create a class for the school administrator's school."""

    school_id = get_user_school_id(db, user_id)

    # If user is a school administrator, invite code should be NULL/None
    if school_id is not None:
        invite_code = None
    
    # Otherwise, user must be a tutor and invite code should be generated
    else:
        # Generate an invite code until it is unique
        while True: 
            invite_code = create_invite_code()
            
            invite_code_exists = db.query(Class).filter(Class.invite_code == invite_code).first()
            if not invite_code_exists:
                break


    class_ = Class(
        class_name=class_name,
        class_code=class_code,
        school_id=school_id,
        created_by_id=user_id,
        invite_code=invite_code
    )

    db.add(class_)
    db.commit()
    # Reload from DB so IDs are guaranteed to be generated
    db.refresh(class_)
    
    return class_

def create_account(
    db: Session,
    school_id: int | None,
    role_name: str,
    email: str,
    password_hash: str,
    first_name: str,
    last_name: str
):
    """Create an account for the school administrator's school."""
    
    new_account_role_id = get_role_id(db, role_name)

    account = User(
        role_id=new_account_role_id,
        school_id=school_id,
        email=email,
        password=password_hash,
        first_name=first_name,
        last_name=last_name,
        active=True
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account

def create_homework(
    db: Session,
    class_id: int,
    created_by_id: int,
    title: str,
    description: str,
    set_date: date,
    due_date: date
):
    """Create a homework as a teacher for their class."""

    homework = Homework(
        class_id=class_id,
        created_by_id=created_by_id,
        title=title,
        description=description,
        set_date=set_date,
        due_date=due_date
    )

    db.add(homework)
    db.commit()
    db.refresh(homework)

    return homework

def create_homework_file(
    db: Session,
    file_uuid: str,
    homework_id: int,
    original_filename: str,
    mime_type: str,
    size_bytes: int,
    uploaded_by_teacher_id: int,
    uploaded_at: float
):
    """Create a file upload for homework as a teacher for their class."""
    
    homework_file = HomeworkFile(
        file_uuid=file_uuid,
        homework_id=homework_id,
        original_filename=original_filename,
        mime_type=mime_type,
        size_bytes=size_bytes,
        uploaded_by_teacher_id=uploaded_by_teacher_id,
        uploaded_at=uploaded_at
    )

    db.add(homework_file)
    db.commit()
    # No need to "db.refresh(homework_file)" as DB does not generate any fields

    return homework_file

def create_homework_submission(
    db: Session,
    homework_id: int,
    submitted_by_student_id: int,
    submitted_at: float,
    submission_text: str,
):
    """Create a base homework submission as a student for a specific homework."""

    homework_submission = HomeworkSubmission(
        homework_id=homework_id,
        submitted_by_student_id=submitted_by_student_id,
        submitted_at=submitted_at,
        submission_text=submission_text,
        # status and feedback will be NULL as not specified
    )

    db.add(homework_submission)
    db.commit()
    db.refresh(homework_submission)

    return homework_submission

def create_homework_submission_file(
	db: Session,
    file_uuid: str,
    submission_id: str,
    original_filename: str,
    mime_type: str,
    size_bytes: int,
    uploaded_by_student_id: int,
    uploaded_at: float
):
	"""Create a homework submission file related to a homework submission for a specific homework."""
    
	homework_submission_file = HomeworkSubmissionFile(
        file_uuid=file_uuid,
        submission_id=submission_id,
        original_filename=original_filename,
        mime_type=mime_type,
        size_bytes=size_bytes,
        uploaded_by_student_id=uploaded_by_student_id,
        uploaded_at=uploaded_at
	)
    
	db.add(homework_submission_file)
	db.commit()
	db.refresh(homework_submission_file)

	return homework_submission_file