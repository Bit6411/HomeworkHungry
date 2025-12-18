import uvicorn
from fastapi import FastAPI, Request, Response, Cookie, Depends, status, HTTPException, Form
# added RedirectResponse 08:10 10/12/2025
from fastapi.responses import RedirectResponse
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

from crud import get_user_by_id, get_user_by_email, get_role_name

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
            # Removed the following since JWT is stored in cookie, not header
            # headers = {"WWW-Authenticate": "Bearer"}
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
        samesite="strict",
    )

@app.get("/home")
def authenticated_home_page(db: Session = Depends(get_db), access_token: str | None = Cookie(None)):
    # Check if JWT token is valid. If valid, return the decoded JWT dictionary
    payload = verify_access_token(access_token)
    
    # If user is logged in:
    if payload:
        user_id = payload.get("sub")
        user = get_user_by_id(db, user_id)
        # In future prototypes, HTML templates will be returned instead of JSON depending on role
        return {
            "message": f"Welcome, {user.email}",
            "role": get_role_name(db, user.role_id)
        }
    
    # If user is not logged in or token has expired or token is invalid, redirect to /login
    return RedirectResponse("/login", status_code=302)

# We don't want to this file to be used as a module - we only want it to be run directly
if __name__ == '__main__':
    uvicorn.run("main:app", port=8000, host='127.0.0.1', reload=True)