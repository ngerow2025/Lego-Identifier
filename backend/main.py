# main.py

from fastapi import FastAPI
from routes import api, upload, image_serve_api, crud
from db import init_db, load_csv_data, import_pretrained_images
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="LEGO Classifier API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api.router, prefix="/api")
app.include_router(upload.router, prefix="/api")
app.include_router(image_serve_api.router, prefix="/assets")
app.include_router(crud.router, prefix="/api")


@app.get("/")
def read_root():
    return {"message": "Welcome to the LEGO Classifier API"} 
