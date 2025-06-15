from fastapi import APIRouter
import json
import os

router = APIRouter(
    prefix="/settings",
    tags=["settings"],
)

STUBS_DIR = os.path.join(os.path.dirname(__file__), "..", "stubs")

@router.get("/general")
def get_general_settings():
    with open(os.path.join(STUBS_DIR, "general_settings.json")) as f:
        return json.load(f)
