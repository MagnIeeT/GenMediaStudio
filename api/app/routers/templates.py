from fastapi import APIRouter
import json
import os

router = APIRouter(
    prefix="/templates",
    tags=["templates"],
)

STUBS_DIR = os.path.join(os.path.dirname(__file__), "..", "stubs")

@router.post("/create")
def create_template():
    return {"message": "Template created successfully"}

@router.get("/library")
def get_template_library():
    with open(os.path.join(STUBS_DIR, "template_library.json")) as f:
        return json.load(f)
