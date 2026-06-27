from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"


def get_templates():
    return Jinja2Templates(directory=str(TEMPLATE_DIR))


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    templates = get_templates()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request}
    )


@app.post("/submit", response_class=HTMLResponse)
def submit_form(request: Request, username: str = Form(...), freq: int = Form(...)):
    templates = get_templates()
    return templates.TemplateResponse(
        request=request,
        name="result.html",
        context={
            "request": request,
            "username": username,
            "freq": freq
        }
    )