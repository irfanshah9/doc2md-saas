from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import markitdown
import os

app = FastAPI()

# ✅ Serve static files (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ✅ Setup templates
templates = Jinja2Templates(directory="templates")

# Landing page
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Demo page
@app.get("/demo", response_class=HTMLResponse)
def demo(request: Request):
    return templates.TemplateResponse("demo.html", {"request": request})

# API docs page
@app.get("/api", response_class=HTMLResponse)
def api_docs(request: Request):
    return templates.TemplateResponse("api.html", {"request": request})

# Convert API
@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    filename = file.filename.lower()
    if not any(filename.endswith(ext) for ext in [".pdf", ".docx", ".pptx", ".html"]):
        return {"error": "Unsupported file format"}
    
    # Save file temporarily
    tmp_path = f"temp_{file.filename}"
    with open(tmp_path, "wb") as f:
        f.write(await file.read())

    # Convert to Markdown
    md = markitdown.MarkItDown()
    try:
        result = md.convert(tmp_path)
    except Exception as e:
        os.remove(tmp_path)
        return {"error": str(e)}

    os.remove(tmp_path)
    return result.text_content
