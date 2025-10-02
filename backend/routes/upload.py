# routes/upload.py

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from db import SessionLocal
from models import UnconfirmedImage
from uuid import uuid4
import os
from datetime import datetime
from typing import List

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

router = APIRouter()

@router.post("/upload")
async def upload_images(files: List[UploadFile] = File(...)):
    session: Session = SessionLocal()
    uploaded_ids = []

    for file in files:
        ext = os.path.splitext(file.filename)[1]
        if ext.lower() not in [".jpg", ".jpeg", ".png"]:
            raise HTTPException(status_code=400, detail="Only image files allowed")

        uid = f"{uuid4().hex}{ext}"
        path = os.path.join(UPLOAD_DIR, uid)
        with open(path, "wb") as f:
            f.write(await file.read())

        img = UnconfirmedImage(
            filename=uid,
            upload_time=datetime.utcnow().isoformat(),
            predicted_part_num=None,  # Placeholder for predictions
            predicted_color_id=None  # Placeholder for predictions
        )
        session.add(img)
        session.flush()  # assign id
        uploaded_ids.append(img.id)

    session.commit()
    session.close()
    return {"uploaded_ids": uploaded_ids}
