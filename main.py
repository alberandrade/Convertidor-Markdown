import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from markitdown import MarkItDown

OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "output"))
PORT = int(os.getenv("PORT", "8000"))

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Convertidor Markdown", version="1.0.0")
md_converter = MarkItDown()

EXTENSION_TO_FORMAT = {
    ".pdf": "PDF",
    ".docx": "Word",
    ".doc": "Word",
    ".pptx": "PowerPoint",
    ".ppt": "PowerPoint",
    ".xlsx": "Excel",
    ".xls": "Excel",
    ".html": "HTML",
    ".htm": "HTML",
    ".csv": "CSV",
    ".txt": "Plain Text",
    ".rtf": "RTF",
    ".odt": "OpenDocument Text",
    ".epub": "EPUB",
    ".zip": "ZIP Archive",
    ".jpg": "JPEG Image",
    ".jpeg": "JPEG Image",
    ".png": "PNG Image",
    ".gif": "GIF Image",
    ".mp3": "MP3 Audio",
    ".wav": "WAV Audio",
    ".mp4": "MP4 Video",
    ".json": "JSON",
    ".xml": "XML",
    ".yaml": "YAML",
    ".yml": "YAML",
}


def build_frontmatter(title: str, source_file: str, original_format: str) -> str:
    date = datetime.now().strftime("%Y-%m-%d")
    return (
        "---\n"
        f"title: {title}\n"
        f"source_file: {source_file}\n"
        f"date: {date}\n"
        f"original_format: {original_format}\n"
        "---\n\n"
    )


def convert_file(file_path: Path, original_name: str) -> tuple[str, str]:
    ext = Path(original_name).suffix.lower()
    original_format = EXTENSION_TO_FORMAT.get(ext, ext.lstrip(".").upper() or "Unknown")
    title = Path(original_name).stem

    result = md_converter.convert(str(file_path))
    content = result.text_content

    frontmatter = build_frontmatter(title, original_name, original_format)
    full_content = frontmatter + content

    out_name = Path(original_name).stem + ".md"
    out_path = OUTPUT_DIR / out_name

    # Avoid name collisions
    counter = 1
    while out_path.exists():
        out_path = OUTPUT_DIR / f"{Path(original_name).stem}_{counter}.md"
        counter += 1

    out_path.write_text(full_content, encoding="utf-8")
    return full_content, str(out_path)


@app.get("/", response_class=HTMLResponse)
async def index():
    html_path = Path(__file__).parent / "static" / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    suffix = Path(file.filename).suffix or ".tmp"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = Path(tmp.name)

    try:
        content, saved_path = convert_file(tmp_path, file.filename)
    except Exception as exc:
        tmp_path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Error al convertir: {exc}")
    finally:
        tmp_path.unlink(missing_ok=True)

    return JSONResponse({
        "filename": Path(saved_path).name,
        "saved_path": saved_path,
        "markdown": content,
    })


@app.post("/convert-batch")
async def convert_batch(folder_path: str = Form(...)):
    folder = Path(folder_path)
    if not folder.exists() or not folder.is_dir():
        raise HTTPException(status_code=400, detail="La ruta no existe o no es una carpeta")

    supported_exts = set(EXTENSION_TO_FORMAT.keys())
    files = [f for f in folder.rglob("*") if f.is_file() and f.suffix.lower() in supported_exts]

    if not files:
        raise HTTPException(status_code=400, detail="No se encontraron archivos soportados en la carpeta")

    results = []
    for file_path in files:
        try:
            content, saved_path = convert_file(file_path, file_path.name)
            results.append({
                "source": str(file_path),
                "saved_path": saved_path,
                "filename": Path(saved_path).name,
                "success": True,
                "markdown": content,
            })
        except Exception as exc:
            results.append({
                "source": str(file_path),
                "success": False,
                "error": str(exc),
            })

    return JSONResponse({"total": len(files), "results": results})


@app.get("/download/{filename}")
async def download(filename: str):
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    # Prevent path traversal
    if not file_path.resolve().is_relative_to(OUTPUT_DIR.resolve()):
        raise HTTPException(status_code=403, detail="Acceso denegado")
    return FileResponse(path=file_path, filename=filename, media_type="text/markdown")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
