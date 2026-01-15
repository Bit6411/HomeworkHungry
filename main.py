import uvicorn
from fastapi import FastAPI, Request, Response, Cookie, Query, Depends, status, HTTPException, Form, Body
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import Base, engine, get_db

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
    get_pending_school_admins,
    set_active,
    search_classes,
    search_accounts
)

# Create all database tables defined in "models.py", if not created already
Base.metadata.create_all(bind=engine)

# Use following line in production
# app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(name="index.html", request=request)

@app.get("/login")
def render_login(request: Request, access_token: str | None = Cookie(None)):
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

    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)
    
    # If user is logged in:
    if payload:
        user_id = payload.get("sub")
        user = get_user_by_id(db, user_id)
        # In future prototypes, HTML templates will be returned instead of JSON depending on role
        
        if get_role_name(db, user.role_id) == "website_administrator":
            pending_school_admins = get_pending_school_admins(db)
            response = templates.TemplateResponse(
                name="website-admin-home.html", 
                request=request,
                context={
                    "first_name": user.first_name,
                    "pending_school_admins": pending_school_admins
                }
            )
        
        elif get_role_name(db, user.role_id) == "school_administrator":
            response = templates.TemplateResponse(
                name="school-admin-home.html",
                request=request,
                context={
                    "first_name": user.first_name
                }
            )
        
        else:
            # Used JSONResponse as headers cannot be set when returning a dictionary alone (internal server error)
            response = JSONResponse({
                "message": f"Welcome, {user.email}",
                "role": get_role_name(db, user.role_id)
            })

        # Set no-cache headers to prevent caching of the home page
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, proxy-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

        return response
    
    # If user is not logged in or token has expired or token is invalid, redirect to /login
    return RedirectResponse("/login", status_code=302)

@app.patch("/users/{user_id}/update-active")
def update_user_active(
    user_id: int,
    db: Session = Depends(get_db), 
    access_token: str | None = Cookie(None),
    active: bool = Body(..., embed=True)
):
    
    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)
    
    # If user is logged in:
    if payload:
        current_user_id = payload.get("sub")
        current_user = get_user_by_id(db, current_user_id)
        
        if get_role_name(db, current_user.role_id) == "website_administrator":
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
            user = set_active(db, user_id, active)
            
            if active is True:
                detail = f"User {user_id} ({user.email}) account has been approved"
            else:
                detail = f"User {user_id} ({user.email}) account has not been approved"

            return {
                "detail": detail,
                "user_id": user_id,
                "active": user.active
            }
        
        # If user is not a website administrator
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a website administrator"
        )
    
    # If user is not logged in
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="You are not logged in"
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

    # If user is logged in:
    if payload:
        current_user_id = payload.get("sub")
        current_user = get_user_by_id(db, current_user_id)
        
        if get_role_name(db, current_user.role_id) != "school_administrator":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a school administrator"
            )
        
        classes = search_classes(db, current_user_id, q, limit, offset)

        return classes

    # If user is not logged in
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="You are not logged in"
    )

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

    # If user is logged in:
    if payload:
        current_user_id = payload.get("sub")
        current_user = get_user_by_id(db, current_user_id)
        
        if get_role_name(db, current_user.role_id) != "school_administrator":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a school administrator"
            )
        
        classes = search_accounts(db, current_user_id, q, limit, offset)

        return classes

    # If user is not logged in
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="You are not logged in"
    )

@app.post("/logout") 
def logout(access_token: str | None = Cookie(None)):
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