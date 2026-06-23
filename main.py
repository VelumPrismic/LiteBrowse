import os
import uuid
import jinja2
from fastapi import FastAPI, Request, Form, UploadFile, File, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates
import db_utils

os.makedirs(db_utils.UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="LiteBrowse")
app.mount("/static", StaticFiles(directory="static"), name="static")

jinja_env = jinja2.Environment(
    loader=jinja2.FileSystemLoader("templates"),
    autoescape=jinja2.select_autoescape(),
    auto_reload=False,
    cache_size=0
)
templates = Jinja2Templates(env=jinja_env)


def format_value(value):
    if value is None:
        return "NULL"
    if isinstance(value, bytes):
        return "[BLOB: {} bytes]".format(len(value))
    return str(value)

templates.env.filters["format_value"] = format_value


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, error: str = ""):
    databases = db_utils.list_databases()
    return templates.TemplateResponse(request, "index.html", {
        "databases": databases,
        "error": error
    })


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.endswith(('.db', '.sqlite', '.sqlite3')):
        return RedirectResponse(url="/?error=Invalid file type. Accepted: .db, .sqlite, .sqlite3", status_code=303)
    db_id = str(uuid.uuid4())[:8]
    save_path = os.path.join(db_utils.UPLOAD_DIR, "{}_{}".format(db_id, file.filename))
    content = await file.read()
    if content[:16] != b'SQLite format 3\x00':
        return RedirectResponse(url="/?error=Not a valid SQLite database file", status_code=303)
    with open(save_path, "wb") as f:
        f.write(content)
    return RedirectResponse(url="/browse/{}".format(db_id), status_code=303)


@app.get("/browse/{db_id}", response_class=HTMLResponse)
async def dashboard(request: Request, db_id: str):
    tables, db_file = db_utils.get_tables(db_id)
    if tables is None:
        return RedirectResponse(url="/?error=Database not found", status_code=303)
    table_info = []
    for table in tables:
        count = db_utils.get_row_count(db_id, table)
        table_info.append({"name": table, "rows": count})
    return templates.TemplateResponse(request, "dashboard.html", {
        "db_id": db_id,
        "db_file": db_file,
        "tables": table_info
    })


@app.get("/browse/{db_id}/{table_name}", response_class=HTMLResponse)
async def table_view(
    request: Request,
    db_id: str,
    table_name: str,
    page: int = Query(1),
    search: str = Query(None),
    sort_col: str = Query(None),
    sort_dir: str = Query("asc")
):
    rows, columns, pk = db_utils.get_rows(db_id, table_name, page=page, search=search, sort_col=sort_col, sort_dir=sort_dir)
    total_rows = db_utils.get_row_count(db_id, table_name, search=search)
    total_pages = max(1, (total_rows + 99) // 100)
    _, db_file = db_utils.get_tables(db_id)
    return templates.TemplateResponse(request, "table.html", {
        "db_id": db_id,
        "db_file": db_file,
        "table_name": table_name,
        "columns": columns,
        "pk": pk,
        "rows": rows,
        "page": page,
        "total_pages": total_pages,
        "total_rows": total_rows,
        "search": search or "",
        "sort_col": sort_col or "",
        "sort_dir": sort_dir
    })


@app.get("/api/{db_id}/{table_name}/row")
async def get_row_api(db_id: str, table_name: str, pk_col: str = Query(...), pk_val: str = Query(...)):
    row = db_utils.get_row(db_id, table_name, pk_col, pk_val)
    if row is None:
        return JSONResponse({"error": "Row not found"}, status_code=404)
    return JSONResponse(dict(row))


@app.post("/browse/{db_id}/{table_name}/edit")
async def edit_row(db_id: str, table_name: str, request: Request):
    form = await request.form()
    data = dict(form)
    pk_col = data.pop("_pk_col", "")
    pk_val = data.pop("_pk_val", "")
    db_utils.update_row(db_id, table_name, pk_col, pk_val, data)
    referer = request.headers.get("referer", "/browse/{}/{}".format(db_id, table_name))
    return RedirectResponse(url=referer, status_code=303)


@app.post("/browse/{db_id}/{table_name}/delete")
async def delete_row(db_id: str, table_name: str, request: Request, pk_col: str = Form(...), pk_val: str = Form(...)):
    db_utils.delete_row(db_id, table_name, pk_col, pk_val)
    referer = request.headers.get("referer", "/browse/{}/{}".format(db_id, table_name))
    return RedirectResponse(url=referer, status_code=303)


@app.post("/delete/{db_id}")
async def delete_database(db_id: str):
    db_utils.delete_database(db_id)
    return RedirectResponse(url="/", status_code=303)


@app.get("/download/{db_id}")
async def download(db_id: str):
    db_path = db_utils.get_db_path(db_id)
    if not db_path:
        return RedirectResponse(url="/?error=Database not found", status_code=303)
    filename = os.path.basename(db_path)
    return FileResponse(db_path, media_type="application/octet-stream", filename=filename)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
