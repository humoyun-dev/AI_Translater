import os
import shutil
import asyncio
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..auth import get_current_user
from ..users.models import User
from . import schemas, models
from .utils import ensure_dirs, UPLOADS_DIR, timestamped_filename
from .services import process_translation


router = APIRouter(prefix="/translations", tags=["translations"])


@router.post("/upload/", response_class=FileResponse)
async def upload_and_translate(
    file: UploadFile = File(...),
    source_lang: str = Form(...),
    target_lang: str = Form(...),
    genre: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ensure_dirs()

    # Save uploaded file to temp/uploads
    filename = timestamped_filename("upload", file.filename)
    upload_path = UPLOADS_DIR / filename
    try:
        with open(upload_path, "wb") as out:
            shutil.copyfileobj(file.file, out)
    finally:
        await file.close()

    # Create DB job record (pending)
    job = models.TranslationJob(
        user_id=current_user.id,
        source_lang=source_lang,
        target_lang=target_lang,
        genre=genre,
        file_path=str(upload_path),
        status="processing",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    # Process translation
    try:
        out_path = await process_translation(str(upload_path), source_lang, target_lang, genre)
        job.translated_file_path = out_path
        job.status = "done"
        db.commit()
    except Exception as e:
        job.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Translation failed: {e}")

    # Return the resulting file as response
    return FileResponse(path=job.translated_file_path, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", filename=Path(job.translated_file_path).name)
