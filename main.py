from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import os

app = FastAPI()

templates = Jinja2Templates(directory="templates")

PAGES_FOLDER = "pages"


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )


@app.get("/search", response_class=HTMLResponse)
def search(request: Request, q: str):

    results = []

    for file in os.listdir(PAGES_FOLDER):

        with open(os.path.join(PAGES_FOLDER, file), encoding="utf8") as f:
            content = f.read().lower()

            score = content.count(q.lower())

            results.append({
                "document": file,
                "score": score
            })

    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "results": results}
    )