import re
import zipfile
import pymupdf
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response, FileResponse

class Settings(BaseSettings):
    openapi_url: str = "/openapi.json"
    model_config = SettingsConfigDict(env_file='.env')

settings = Settings()

app = FastAPI(openapi_url=settings.openapi_url)

MANGA_DIR = Path("manga")

def natural_key(s):
    # Split into digit/non-digit runs so "Chap 2" sorts before "Chap 10"
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]

def names() -> set[str]:
    return {
        p.stem
        for p in MANGA_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".cbz", ".pdf"}
    }

def image_list(z):
    return sorted((n for n in z.namelist()
                   if n.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))),
                  key=natural_key)

@app.get("/")
def home():
    # no-cache: browsers must re-check index.html each load, so changes show up right away
    return FileResponse("index.html", headers={"Cache-Control": "no-cache"})

@app.get("/manga")
def manga_list():
    return names()

@app.get("/manga/{name}")
def info(name: str):
    cbz_path = MANGA_DIR / f"{name}.cbz"
    pdf_path = MANGA_DIR / f"{name}.pdf"

    if name not in names():
        raise HTTPException(404)
    if cbz_path.is_file():
      with zipfile.ZipFile(cbz_path) as z:
        return {"pages": len(image_list(z))}

    if pdf_path.is_file():
      with pymupdf.open(pdf_path) as doc:
        return {"pages": len(doc)}


@app.get("/manga/{name}/{i}")
def page(name: str, i: int):
    if name not in names():
        raise HTTPException(404)
    cbz_path = MANGA_DIR / f"{name}.cbz"
    pdf_path = MANGA_DIR / f"{name}.pdf"

    if cbz_path.is_file():
      with zipfile.ZipFile(MANGA_DIR / f"{name}.cbz") as z:
          images = image_list(z)
          if (not 0 <= i < len(images)):
            raise HTTPException(404)
          return Response(z.read(images[i]), headers={"Cache-Control": "max-age=86400"})

    if pdf_path.is_file():
        with pymupdf.open(pdf_path) as doc:
            if not 0 <= i < len(doc):
                raise HTTPException(404)
            pix = doc[i].get_pixmap(dpi=150)
            return Response(
                pix.tobytes("png"),
                media_type="image/png",
                headers={"Cache-Control": "max-age=86400"},
            )
