
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from db import SessionLocal
from models import (
    Color, PartCategory, Part, Element,
    ConfirmedImage, UnconfirmedImage
)
import os

router = APIRouter()

def generic_get_all(model):
    session = SessionLocal()
    items = session.query(model).all()
    session.close()
    return items

def generic_get_by_id(model, id_):
    session = SessionLocal()
    item = session.query(model).filter(model.id == id_).first()
    session.close()
    if not item:
        raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
    return item

# Colors
@router.get("/colors")
def get_all_colors():
    return generic_get_all(Color)

@router.get("/colors/{id}")
def get_color(id: int):
    return generic_get_by_id(Color, id)

# Part Categories
@router.get("/part_categories")
def get_all_categories():
    return generic_get_all(PartCategory)

@router.get("/part_categories/{id}")
def get_category(id: int):
    return generic_get_by_id(PartCategory, id)

# Parts
@router.get("/parts")
def get_all_parts():
    return generic_get_all(Part)

@router.get("/parts/{part_num}")
def get_part(part_num: str):
    session = SessionLocal()
    part = session.query(Part).filter(Part.part_num == part_num).first()
    session.close()
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")
    return part

# Elements
@router.get("/elements")
def get_all_elements():
    return generic_get_all(Element)

@router.get("/elements/{element_id}")
def get_element(element_id: str):
    session = SessionLocal()
    element = session.query(Element).filter(Element.element_id == element_id).first()
    session.close()
    if not element:
        raise HTTPException(status_code=404, detail="Element not found")
    return element


@router.get("/confirmed_images")
def get_all_confirmed_images():
    session = SessionLocal()
    images = session.query(ConfirmedImage).all()
    result = [exclude_fields(img, {"filename"}) for img in images]
    session.close()
    return result

@router.get("/confirmed_images/{id}")
def get_confirmed_image_meta(id: int):
    session = SessionLocal()
    img = session.query(ConfirmedImage).filter_by(id=id).first()
    session.close()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")
    return exclude_fields(img, {"filename"})


@router.get("/unconfirmed_images")
def get_all_unconfirmed_images():
    session = SessionLocal()
    images = session.query(UnconfirmedImage).all()
    result = [exclude_fields(img, {"filename"}) for img in images]
    session.close()
    return result

@router.get("/unconfirmed_images/{id}")
def get_unconfirmed_image_meta(id: int):
    session = SessionLocal()
    img = session.query(UnconfirmedImage).filter_by(id=id).first()
    session.close()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")
    return exclude_fields(img, {"filename"})


    