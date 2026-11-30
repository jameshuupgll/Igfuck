from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import tasks as task_mgr

app = FastAPI()
templates = Jinja2Templates(directory="templates")

PASSWORD = "jamesabbu"
COOKIE_NAME = "panel_auth"

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    if request.cookies.get(COOKIE_NAME) != PASSWORD:
        return templates.TemplateResponse("index.html", {"request": request, "show_login": True})
    return templates.TemplateResponse("index.html", {"request": request, "show_login": False, "tasks": task_mgr.tasks})

@app.post("/login")
async def login(password: str = Form(...)):
    if password == PASSWORD:
        resp = RedirectResponse("/", status_code=303)
        resp.set_cookie(COOKIE_NAME, PASSWORD, httponly=True)
        return resp
    raise HTTPException(status_code=401, detail="Galat password")

@app.post("/add_attack")
async def add_attack(request: Request, session_id: str = Form(...), group_url: str = Form(...), target: str = Form(...)):
    if request.cookies.get(COOKIE_NAME) != PASSWORD:
        raise HTTPException(status_code=401)
    task_mgr.create_task(session_id, group_url, "attack", {"target": target})
    return RedirectResponse("/", status_code=303)

@app.post("/add_name_changer")
async def add_name_changer(request: Request, session_id: str = Form(...), group_url: str = Form(...), target: str = Form(...)):
    if request.cookies.get(COOKIE_NAME) != PASSWORD:
        raise HTTPException(status_code=401)
    task_mgr.create_task(session_id, group_url, "name_changer", {"target": target})
    return RedirectResponse("/", status_code=303)

@app.post("/stop/{task_id}")
async def stop(task_id: str, request: Request):
    if request.cookies.get(COOKIE_NAME) != PASSWORD:
        raise HTTPException(status_code=401)
    task_mgr.stop_task(task_id)
    return RedirectResponse("/", status_code=303)
