from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from db import SessionLocal
from models import Color, PartCategory, Part, Element, ConfirmedImage, UnconfirmedImage

router = APIRouter()

# ----------------------
# IMAGE SERVING
# ----------------------

@router.get("/images/{image_id}")
async def get_confirmed_image(image_id: int):
    session = SessionLocal()
    image = session.query(ConfirmedImage).filter_by(id=image_id).first()
    session.close()

    if not image:
        raise HTTPException(status_code=404, detail="Confirmed image not found")

    # Try to serve from pretrained directory first
    path = os.path.join("static/images", image.filename)
    if not os.path.exists(path):
        # Then try from uploads (user confirmed image)
        path = os.path.join("uploads", image.filename)
        if not os.path.exists(path):
            raise HTTPException(status_code=404, detail="Image file not found")

    return FileResponse(path)

@router.get("/imagesUnconfirmed/{image_id}")
async def get_unconfirmed_image(image_id: int):
    session = SessionLocal()
    image = session.query(UnconfirmedImage).filter_by(id=image_id).first()
    session.close()

    if not image:
        raise HTTPException(status_code=404, detail="Unconfirmed image not found")

    path = os.path.join("uploads", image.filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Image file not found")

    return FileResponse(path)
