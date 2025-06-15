from fastapi import FastAPI
from .routers import brand_kit, templates, image_generation, settings

app = FastAPI()

app.include_router(brand_kit.router)
app.include_router(templates.router)
app.include_router(image_generation.router)
app.include_router(settings.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the GenMediaStudio API"}
