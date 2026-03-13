import os
import string
import uuid
from datetime import date, datetime, timezone

import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response, Cookie, Query, Depends, status, HTTPException, Form, Body, UploadFile, File
from fastapi.responses import RedirectResponse, JSONResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from database import Base, engine, get_db

from utils import get_file_size

from auth import (
    hash_password, 
    verify_password, 
    create_access_token,
    verify_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

from crud import (
    get_user_by_id, 
    get_user_by_email, 
    get_role_name,
    get_homework_by_id,
    get_class_by_class_code_and_school_id,
    get_corresponding_class_for_homework,
    get_homeworks_for_teacher,
    get_homeworks_for_student,
    get_teacher_file_attachments_for_homework,
    get_student_submissions_for_homework,
    get_homework_file_by_file_uuid_and_homework_id,
    get_pending_school_admins,
    role_name_exists,
    class_exists,
    homework_exists,
    teacher_in_class,
    student_in_class,
    teacher_set_homework,
    set_active,
    search_classes,
    search_accounts,
    create_class,
    create_account,
    create_homework,
    create_homework_file,
    create_homework_submission,
    create_homework_submission_file
)

from schemas import (
    UserSetActive,
    UserSetActiveOut,
    ClassCreate,
    ClassOut,
    SchoolAdminUserCreate,
    SchoolAdminUserOut,
    UserSummary,
    ClassSummary,
    FileSummary,
    HomeworkCreate,
    HomeworkOut,
    TeacherHomeworkSummaryOut,
    StudentHomeworkSummaryOut,
    StudentHomeworkDetailOut,
    HomeworkFileOut,
    HomeworkSubmissionOut
)

UPLOAD_DIR = "uploads"

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all database tables defined in "models.py", if not created already
    Base.metadata.create_all(bind=engine)

    # Create "uploads" directory to store user files, if not created already
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # App starts running, anything after "yield" are shutdown tasks
    yield

# Use following line in production
# app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app = FastAPI(lifespan=lifespan)
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def index(request: Request):
    """Root page for HomeworkHungry."""

    return templates.TemplateResponse(name="index.html", request=request)

@app.get("/login")
def render_login(request: Request, access_token: str | None = Cookie(None)):
    """Login page for HomeworkHungry."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)
    
    # If user is logged in:
    if payload:
        return RedirectResponse("/home", status_code=302)
    
    # If user is not logged in
    response = templates.TemplateResponse(name="login.html", request=request)
    # Set no-cache headers to prevent caching of the login page
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, proxy-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    return response

@app.post("/login")
async def login(
    response: Response,
    db: Session = Depends(get_db),
    email: str | None = Form(None),
    password: str | None = Form(None)
):
    """API endpoint to log in to HomeworkHungry."""
    
    user = get_user_by_email(db, email)
    
    # If user does not exist, or if user exists and password is invalid
    if not user or not verify_password(password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your credentials are invalid"
        )

    # If user has not been approved by website administrator
    if user.active is False:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your account was not approved"
        )

    # If user is pending approval from website administrator
    if user.active is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is pending approval"
        )

    # If credentials are valid, create the access token
    access_token = create_access_token(
        data={"sub": str(user.user_id)}, expires_delta=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    response.set_cookie(
        key="access_token",
        value=access_token,
        # httponly=True means cookie cannot be tampered with using JavaScript
        httponly=True,
        # Set cookie over HTTPS only, not HTTP
        # Use secure=False during development
        # Use secure=True in production
        secure=False,
        samesite="strict"
    )

@app.get("/home")
def authenticated_home_page(
    request: Request, 
    db: Session = Depends(get_db), 
    access_token: str | None = Cookie(None)
):
    """Home page for users logged in which vary according to their role."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)
    
    # If user is not logged in or token has expired or token is invalid, redirect to /login
    if not payload:
        return RedirectResponse("/login", status_code=302)

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    current_user_role = get_role_name(db, current_user.role_id)
    
    # In future prototypes, HTML templates will be returned instead of JSON depending on role
    
    if current_user_role == "website_administrator":
        pending_school_admins = get_pending_school_admins(db)
        response = templates.TemplateResponse(
            name="website-admin-home.html", 
            request=request,
            context={
                "first_name": current_user.first_name,
                "pending_school_admins": pending_school_admins
            }
        )
    
    elif current_user_role == "school_administrator":
        response = templates.TemplateResponse(
            name="school-admin-home.html",
            request=request,
            context={
                "first_name": current_user.first_name
            }
        )
    
    elif current_user_role == "state_school_student":
        response = templates.TemplateResponse(
            name="state-school-student-home.html",
            request=request,
            context={
                "first_name": current_user.first_name
            }
        ) 

    else:
        # Used JSONResponse as headers cannot be set when returning a dictionary alone (internal server error)
        response = JSONResponse({
            "message": f"Welcome, {current_user.email}",
            "role": current_user_role,
        })

    # Set no-cache headers to prevent caching of the home page
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, proxy-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response

@app.patch("/users/{user_id}/update-active", response_model=UserSetActiveOut)
def update_user_active(
    user_id: int,
    user_active_in: UserSetActive,
    db: Session = Depends(get_db), 
    access_token: str | None = Cookie(None)
):
    """API endpoint for website administrators approving/rejecting school administrator accounts."""
    
    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)
    
    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        )
        
    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)

    # If user is not a website administrator
    if get_role_name(db, current_user.role_id) != "website_administrator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a website administrator"
        )
    
    user = get_user_by_id(db, user_id)

    # If user being approved/rejected does not exist
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="A user with this ID does not exist"
        )
    
    # If user being approved/rejected is a website administrator (you do not want to disable your own account)
    if get_role_name(db, user.role_id) == "website_administrator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot enable or disable a website administrator account"
        )
    
    # If user being approved/rejected exists and is not a website administrator
    user = set_active(db, user_id, user_active_in.active)
    
    if user_active_in.active is True:
        detail = f"User {user_id} ({user.email}) account has been approved"
    else:
        detail = f"User {user_id} ({user.email}) account has not been approved"

    return UserSetActiveOut(
        detail=detail,
        user_id=user_id,
        active=user_active_in.active
    )
    
@app.get("/school-admin/classes")
def list_classes(
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None),
    q: str | None = Query(None, max_length=100),
    limit: int = Query(5, ge=1, le=20),
    offset: int = Query(0, ge=0)
):
    """
    Returns all classes (with pagination) the school administrator has created
    that matches the search query for class name or class code (q)

    Query(None, max_length=50) : Accept value between 0-50 characters
    If value not supplied, default to None
    (There is also min_length)
    
    Query(5, ge=1, le=20) : Accept integer "g"reater than or "e"qual to 1 but less than or
    equal to 20
    (There is also gt: "g"reater "t"han and lt: "l"ess "t"han)
    """

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        )
        
    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    
    if get_role_name(db, current_user.role_id) != "school_administrator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a school administrator"
        )
    
    classes = search_classes(db, current_user_id, q, limit, offset)

    return classes

@app.get("/school-admin/accounts")
def list_classes(
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None),
    q: str | None = Query(None, max_length=254),
    limit: int = Query(5, ge=1, le=20),
    offset: int = Query(0, ge=0)
):
    """
    Returns all accounts (with pagination) the school administrator has created
    that matches the search query (q) for their name (first name + last name) or email 

    Follows similar concept to GET /school-admin/classes
    """

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        )

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    
    if get_role_name(db, current_user.role_id) != "school_administrator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a school administrator"
        )
    
    classes = search_accounts(db, current_user_id, q, limit, offset)

    return classes

@app.post("/classes", status_code=status.HTTP_201_CREATED, response_model=ClassOut)
def create_class_endpoint(
    class_in: ClassCreate,
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None),
):
    """API endpoint for school administrators to create classes."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        )
        
    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    
    if get_role_name(db, current_user.role_id) != "school_administrator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a school administrator"
        )

    class_code_exists = get_class_by_class_code_and_school_id(db, class_in.class_code, current_user.school_id)

    if class_code_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This class code already exists for this school"
        )
    
    class_ = create_class(db, current_user_id, class_in.class_name, class_in.class_code)
    return class_

@app.post("/accounts", status_code=status.HTTP_201_CREATED, response_model=SchoolAdminUserOut)
def create_account_endpoint(
    user_in: SchoolAdminUserCreate,
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None),
):
    """API endpoint for school administrators to create accounts."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        )     
        
    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    
    if get_role_name(db, current_user.role_id) != "school_administrator":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a school administrator"
        )

    # Check if role name exists in "roles" table 
    role_exists = role_name_exists(db, user_in.role_name)

    if not role_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An invalid role has been supplied"
        )
    
    # Split email address into list of strings separated by "@" from the right, and get first list value
    # Convert to lowercase to avoid confusion, and email addresses are case-insensitive
    school_admin_email_domain = current_user.email.rsplit("@", 1)[1].lower()
    email_domain = user_in.email.rsplit("@", 1)[1].lower()

    # Check if school admin creating an account for a different organisation
    if email_domain != school_admin_email_domain:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot create user with non-matching email domain"
        )
    
    email_exists = get_user_by_email(db, user_in.email)

    if email_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists for this school"
        )

    # Length check for password enforced in "schemas.py"

    errors = []
    # has_insufficient_characters = False
    has_whitespace = False
    has_lower_char = False
    has_upper_char = False
    has_number = False
    has_special_char = False

    # if len(user_in.password) < 8:
    #     has_insufficient_characters = True
    #     errors.append("Password must contain at least 8 characters")

    for char in user_in.password:
        # Only add error if this is the first occurrence 
        if char.isspace():
            has_whitespace = True
        elif char.islower():
            has_lower_char = True                    
        elif char.isupper():
            has_upper_char = True
        elif char.isnumeric():
            has_number = True
        elif char in string.punctuation:
            has_special_char = True

    if has_whitespace:
        errors.append("Password cannot contain spaces")
    if not has_lower_char:
        errors.append("Password must include a lowercase letter")
    if not has_upper_char:
        errors.append("Password must include an uppercase letter")
    if not has_number:
        errors.append("Password must have at least one number")
    if not has_special_char:
        errors.append("Password must include a special character")

    # If any validation errors, return errors 
    if errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=errors
        )

    school_id = current_user.school_id
    hashed_password = hash_password(user_in.password)

    account = create_account(
        db, 
        school_id, 
        user_in.role_name, 
        user_in.email, 
        hashed_password, 
        user_in.first_name, 
        user_in.last_name
    )

    return SchoolAdminUserOut(
        user_id=account.user_id,
        school_id=account.school_id,
        email=account.email,
        first_name=account.first_name,
        last_name=account.last_name,
        role_name=user_in.role_name,
        active=True
    )

@app.get("/homeworks", response_model=list[StudentHomeworkSummaryOut] | list[TeacherHomeworkSummaryOut])
def get_all_homeworks(
    due_state: str = Query(...),
    db: Session = Depends(get_db), 
    access_token: str | None = Cookie(None)
):
    """API endpoint to retrieve all homeworks a teacher or student has access to."""
    
    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        ) 
    
    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    current_user_role = get_role_name(db, current_user.role_id)

    if current_user_role not in ["state_school_teacher", "tutor", "state_school_student", "home_schooled_student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a teacher, tutor or student"
        )
    
    if current_user_role in ["state_school_teacher", "tutor"]:
        # Allow request for teachers if due_state is either "upcoming" or "past"
        if due_state == "overdue":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Teachers and tutors cannot filter homeworks by overdue"
            )
        
        if due_state not in ["upcoming", "past"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="An invalid due_state has been supplied"
            )

        homework_records = get_homeworks_for_teacher(db, teacher_id=current_user_id, due_state=due_state)
    elif current_user_role in ["state_school_student", "home_schooled_student"]:
        # Allow request for teachers if due_state is either "upcoming", "past", or "overdue"
        
        if due_state not in ["upcoming", "past", "overdue"]:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="An invalid due_state has been supplied"
            )
        
        homework_records = get_homeworks_for_student(db, student_id=current_user_id, due_state=due_state)

    homeworks = []

    for homework_record in homework_records:
        # Retrieve user record of teacher that set this homework
        teacher = get_user_by_id(db, homework_record.created_by_id)

        # Retrieve class record of class that created this homework
        corresponding_class = get_corresponding_class_for_homework(db, homework_id=homework_record.homework_id)
        
        current_date = date.today()
        days_remaining = (homework_record.due_date - current_date).days

        if current_user_role in ["state_school_student", "home_schooled_student"]:
            homework_submissions = get_student_submissions_for_homework(db, student_id=current_user_id, homework_id=homework_record.homework_id)

            if homework_submissions:
                submitted = True
            else:
                submitted = False

            homeworks.append(
                StudentHomeworkSummaryOut(
                    homework_id=homework_record.homework_id,
                    class_summary=ClassSummary(
                        class_id=homework_record.class_id,
                        class_name=corresponding_class.class_name,
                        class_code=corresponding_class.class_code
                    ),
                    created_by=UserSummary(
                        user_id=teacher.user_id,
                        first_name=teacher.first_name,
                        last_name=teacher.last_name
                    ),
                    title=homework_record.title,
                    # DO NOT include description in summary, should be shown when accessing specific homework
                    # description=homework_record.description,
                    set_date=homework_record.set_date,
                    due_date=homework_record.due_date,
                    days_remaining=days_remaining,
                    submitted=submitted
                )
            )
        
        elif current_user_role in ["state_school_teacher", "tutor"]:
            homeworks.append(
                TeacherHomeworkSummaryOut(
                    homework_id=homework_record.homework_id,
                    class_summary=ClassSummary(
                        class_id=homework_record.class_id,
                        class_name=corresponding_class.class_name,
                        class_code=corresponding_class.class_code
                    ),
                    created_by=UserSummary(
                        user_id=teacher.user_id,
                        first_name=teacher.first_name,
                        last_name=teacher.last_name
                    ),
                    title=homework_record.title,
                    # DO NOT include description in summary, should be shown when accessing specific homework
                    # description=homework_record.description,
                    set_date=homework_record.set_date,
                    due_date=homework_record.due_date,
                    days_remaining=days_remaining
                )
            ) 
    
    return homeworks

@app.post("/homeworks", status_code=status.HTTP_201_CREATED, response_model=HomeworkOut)
def create_homework_endpoint(
    homework_in: HomeworkCreate,
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None),
):
    """API endpoint for teachers or tutors to create homeworks for their classes."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        ) 

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)

    if get_role_name(db, current_user.role_id) not in ["state_school_teacher", "tutor"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a teacher or tutor"
        )

    if not class_exists(db, homework_in.class_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The specified class does not exist"
        )

    if not teacher_in_class(db, user_id=current_user_id, class_id=homework_in.class_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this class"
        )            

    # Returns datetime.date(year, month, day) and SQLAlchemy converts to YYYY-MM-DD
    set_date = date.today()
    due_date = homework_in.due_date

    # If due_date is before set_date (same day allowed), disallow homework creation
    if due_date < set_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot set homework with due date before present day"
        )

    homework = create_homework(
        db=db,
        class_id=homework_in.class_id,
        created_by_id=current_user_id,
        title=homework_in.title,
        description=homework_in.description,
        set_date=set_date,
        due_date=homework_in.due_date
    )

    return HomeworkOut(
        homework_id=homework.homework_id,
        class_id=homework.class_id,
        created_by=UserSummary(
            user_id=current_user_id,
            first_name=current_user.first_name,
            last_name=current_user.last_name
        ),
        title=homework.title,
        description=homework.description,
        set_date=homework.set_date,
        due_date=homework.due_date
    )

@app.get("/homeworks/{homework_id}", response_model=StudentHomeworkDetailOut)
def get_homework_details(
    homework_id: int,
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None)
):
    """API endpoint to retrieve details about a specific homework for both teachers and students."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        ) 

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    current_user_role = get_role_name(db, current_user.role_id)

    if current_user_role not in ["state_school_teacher", "tutor", "state_school_student", "home_schooled_student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a teacher, tutor or student"
        )
    
    if not homework_exists(db, homework_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The specified homework does not exist"
        )
    
    corresponding_class = get_corresponding_class_for_homework(db, homework_id=homework_id)
    corresponding_class_id = corresponding_class.class_id
    corresponding_homework = get_homework_by_id(db, homework_id=homework_id)
    teacher = get_user_by_id(db, user_id=corresponding_homework.created_by_id)

    if current_user_role in ["state_school_teacher", "tutor"]:
        if not teacher_set_homework(db, user_id=current_user_id, homework_id=homework_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this homework"
            )
        
    elif current_user_role in ["state_school_student", "home_schooled_student"]:
        if not student_in_class(db, user_id=current_user_id, class_id=corresponding_class_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this homework"
            )

    teacher_attachment_summaries = []
    teacher_attachment_records = get_teacher_file_attachments_for_homework(db, teacher_id=teacher.user_id, homework_id=homework_id)

    for teacher_attachment_record in teacher_attachment_records:
        # Get user record of teacher that uploaded attachment
        teacher_attachment_record_user = get_user_by_id(db, user_id=teacher_attachment_record.uploaded_by_teacher_id)
        
        teacher_attachment_summaries.append(
            FileSummary(
                file_uuid=teacher_attachment_record.file_uuid,
                original_filename=teacher_attachment_record.original_filename,
                mime_type=teacher_attachment_record.mime_type,
                size_bytes=teacher_attachment_record.size_bytes,
                uploaded_by=UserSummary(
                    user_id=teacher_attachment_record_user.user_id,
                    first_name=teacher_attachment_record_user.first_name,
                    last_name=teacher_attachment_record_user.last_name
                ),
                uploaded_at=teacher_attachment_record.uploaded_at
            )
        )

    current_date = date.today()
    days_remaining = (corresponding_homework.due_date - current_date).days

    if current_user_role in ["state_school_student", "home_schooled_student"]:
        return StudentHomeworkDetailOut(
            homework_id=homework_id,
            class_summary=ClassSummary(
                class_id=corresponding_class_id,
                class_name=corresponding_class.class_name,
                class_code=corresponding_class.class_code
            ),
            created_by=UserSummary(
                user_id=corresponding_homework.created_by_id,
                first_name=teacher.first_name,
                last_name=teacher.last_name
            ),
            title=corresponding_homework.title,
            description=corresponding_homework.description,
            set_date=corresponding_homework.set_date,
            due_date=corresponding_homework.due_date,
            days_remaining=days_remaining,
            teacher_attachments=teacher_attachment_summaries
        )
    
    # Need to handle response for ["state_school_teacher", "tutor"] later

@app.get("/homeworks/{homework_id}/view")
def render_homework_details(
    request: Request,
    homework_id: int,
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None)
):
    """Endpoint to render homework details for teachers and students."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        ) 

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    current_user_role = get_role_name(db, current_user.role_id)

    if current_user_role not in ["state_school_teacher", "tutor", "state_school_student", "home_schooled_student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a teacher, tutor or student"
        )
    
    if not homework_exists(db, homework_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The specified homework does not exist"
        )
    
    corresponding_class = get_corresponding_class_for_homework(db, homework_id=homework_id)
    corresponding_class_id = corresponding_class.class_id
    corresponding_homework = get_homework_by_id(db, homework_id=homework_id)
    # To be used 
    teacher = get_user_by_id(db, user_id=corresponding_homework.created_by_id)

    if current_user_role in ["state_school_teacher", "tutor"]:
        if not teacher_set_homework(db, user_id=current_user_id, homework_id=homework_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this homework"
            )
        else:
            # TODO: Should have a teacher-homework.html template response once created
            pass
        
    elif current_user_role in ["state_school_student", "home_schooled_student"]:
        if not student_in_class(db, user_id=current_user_id, class_id=corresponding_class_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this homework"
            )
        else:
            response = templates.TemplateResponse(
                name="student-homework.html",
                context={
                    "first_name": current_user.first_name,
                    "homework_title": corresponding_homework.title
                },
                request=request
            )
    return response

@app.get("/homeworks/{homework_id}/files/{file_uuid}")
def get_homework_file(
    homework_id: int,
    file_uuid: str,
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None)
):
    """API endpoint to return preview of uploaded files for a homework from teacher or tutor."""
    
    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        ) 

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)
    current_user_role = get_role_name(db, current_user.role_id)

    if current_user_role not in ["state_school_teacher", "tutor", "state_school_student", "home_schooled_student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a teacher, tutor or student"
        )

    if not homework_exists(db, homework_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The specified homework does not exist"
        )
    
    corresponding_class_id = get_corresponding_class_for_homework(db, homework_id=homework_id).class_id

    if current_user_role in ["state_school_teacher", "tutor"]:
        if not teacher_set_homework(db, user_id=current_user_id, homework_id=homework_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this homework"
            )
        
    elif current_user_role in ["state_school_student", "home_schooled_student"]:
        if not student_in_class(db, user_id=current_user_id, class_id=corresponding_class_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this homework"
            )

    file = get_homework_file_by_file_uuid_and_homework_id(db, file_uuid=file_uuid, homework_id=homework_id)    
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The specified file does not exist"
        )
    
    # Return file with original filename instead of UUID as a preview in browser
    return FileResponse(
        path=f"{UPLOAD_DIR}/{file_uuid}",
        media_type=file.mime_type,
        headers={
            "Content-Disposition": f"inline; filename={file.original_filename}"
        }
    )

@app.post("/homeworks/{homework_id}/files", status_code=status.HTTP_201_CREATED, response_model=list[HomeworkFileOut])
def upload_homework_file(
    homework_id: int,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None)
):
    """API endpoint for teachers or tutors to upload files for their homework."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        ) 

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)

    if get_role_name(db, current_user.role_id) not in ["state_school_teacher", "tutor"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a teacher or tutor"
        )

    if not homework_exists(db, homework_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The specified homework does not exist"
        )

    corresponding_class_id = get_corresponding_class_for_homework(db, homework_id=homework_id).class_id

    if not teacher_in_class(db, user_id=current_user_id, class_id=corresponding_class_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this homework"
        )    
    
    if not teacher_set_homework(db, user_id=current_user_id, homework_id=homework_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are in the same class this homework was set for, but you did not create this homework"
        )
    
    # Convert present datetime to float Unix timestamp
    uploaded_at = datetime.now(timezone.utc).timestamp()

    # Store a list of uploaded files
    uploaded = []

    for file in files:
        # uuid.uuid4() is a UUID object, so cast to str to match DB data type
        file_uuid = str(uuid.uuid4())

        # Store the uploaded file as a UUID in "uploads" folder
        with open(f"{UPLOAD_DIR}/{file_uuid}", "wb") as f:
            f.write(file.file.read())

        homework_file = create_homework_file(
            db=db,
            file_uuid=file_uuid,
            homework_id=homework_id,
            original_filename=file.filename,
            mime_type=file.content_type,
            size_bytes=get_file_size(file),
            uploaded_by_teacher_id=current_user_id,
            uploaded_at=uploaded_at
        )

        uploaded.append(
            HomeworkFileOut(
                file_uuid=homework_file.file_uuid,
                homework_id=homework_file.homework_id,
                original_filename=homework_file.original_filename,
                mime_type=homework_file.mime_type,
                size_bytes=homework_file.size_bytes,
                uploaded_by=UserSummary(
                    user_id=current_user.user_id,
                    first_name=current_user.first_name,
                    last_name=current_user.last_name
                ),
                uploaded_at=homework_file.uploaded_at
            )
        )

    return uploaded

@app.post("/homeworks/{homework_id}/submissions", status_code=status.HTTP_201_CREATED, response_model=HomeworkSubmissionOut)
def submit_homework(
    homework_id: int,
    submission_text: str | None = Form(None),
    files: list[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    access_token: str | None = Cookie(None)    
):
    """API endpoint for students to submit homework."""

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)

    # If user is not logged in:
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are not logged in"
        ) 

    current_user_id = payload.get("sub")
    current_user = get_user_by_id(db, current_user_id)

    if get_role_name(db, current_user.role_id) not in ["state_school_student", "home_schooled_student"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a student"
        )
    
    if not homework_exists(db, homework_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="The specified homework does not exist"
        )
    
    corresponding_class_id = get_corresponding_class_for_homework(db, homework_id=homework_id).class_id

    if not student_in_class(db, user_id=current_user_id, class_id=corresponding_class_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this homework"
        )
    
    # If submission_text is not empty
    if submission_text:
        # Remove preceding and trailing whitespace
        submission_text = submission_text.strip()

        # If submission_text is just whitespace originally
        if submission_text == "":
            submission_text = None
    else:
        submission_text = None

    # Submission must have non-empty text or at least one file attached.
    if submission_text is None and not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Submission must include text or at least one file"
        )

    # Convert present datetime to float Unix timestamp
    submitted_at = datetime.now(timezone.utc).timestamp()
    
    homework_submission = create_homework_submission(
        db=db,
        homework_id=homework_id,
        submitted_by_student_id=current_user_id,
        submitted_at=submitted_at,
        submission_text=submission_text
    )

    uploaded_files = []

    # If files have been uploaded
    if files:
        submission_id = homework_submission.submission_id

        for file in files:
            # uuid.uuid4() is a UUID object, so cast to str to match DB data type
            file_uuid = str(uuid.uuid4())

            # Store the uploaded file as a UUID in "uploads" folder
            with open(f"{UPLOAD_DIR}/{file_uuid}", "wb") as f:
                f.write(file.file.read())

            homework_submission_file = create_homework_submission_file(
                db=db,
                file_uuid=file_uuid,
                submission_id=submission_id,
                original_filename=file.filename,
                mime_type=file.content_type,
                size_bytes=get_file_size(file),
                uploaded_by_student_id=current_user_id,
                uploaded_at=submitted_at
            )

            uploaded_files.append(
                FileSummary(
                    file_uuid=homework_submission_file.file_uuid,
                    original_filename=homework_submission_file.original_filename,
                    mime_type=homework_submission_file.mime_type,
                    size_bytes=homework_submission_file.size_bytes,
                    uploaded_by=UserSummary(
                        user_id=current_user_id,
                        first_name=current_user.first_name,
                        last_name=current_user.last_name
                    ),
                    uploaded_at=homework_submission_file.uploaded_at
                )
            )

    return HomeworkSubmissionOut(
        submission_id=homework_submission.submission_id,
        homework_id=homework_id,
        submission_text=submission_text,
        submitted_at=submitted_at,
        files=uploaded_files
    )

@app.post("/logout") 
def logout():
    """API endpoint to log out of HomeworkHungry."""

    # No need to check if user is logged in, just delete the cookie if it exists and redirect seamlessly to /
    
    # Return 303 since POST request will result in a GET request to /
    response = RedirectResponse("/", status_code=303)
    # Ensure the types of cookies (httponly, secure, samesite) match exactly as it was set
    response.delete_cookie(
        key="access_token",
        path="/",
        # httponly=True means cookie cannot be tampered with using JavaScript
        httponly=True,
        # Set cookie over HTTPS only, not HTTP
        # Use secure=False during development
        # Use secure=True in production
        secure=False,
        samesite="strict"
    )

    return response

# We don't want to this file to be used as a module - we only want it to be run directly
if __name__ == '__main__':
    uvicorn.run("main:app", port=8000, host='127.0.0.1', reload=True)