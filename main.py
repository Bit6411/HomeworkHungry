import uvicorn
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

# Use following line in production
# app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(name="index.html", request=request)

@app.get("/login")
def render_login(request: Request):
    return templates.TemplateResponse(name="login.html", request=request)

# We don't want to this file to be used as a module - we only want it to be run directly
if __name__ == '__main__':
    uvicorn.run("main:app", port=8000, host='127.0.0.1', reload=True)