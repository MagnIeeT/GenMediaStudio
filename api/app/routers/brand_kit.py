from fastapi import APIRouter
import json
import os

router = APIRouter(
    prefix="/brand-kit",
    tags=["brand-kit"],
)

STUBS_DIR = os.path.join(os.path.dirname(__file__), "..", "stubs")

@router.get("/color-palette")
def get_color_palette():
    with open(os.path.join(STUBS_DIR, "color_palette.json")) as f:
        return json.load(f)

@router.get("/logo-set")
def get_logo_set():
    with open(os.path.join(STUBS_DIR, "logo_set.json")) as f:
        return json.load(f)

@router.get("/fonts-styling")
def get_fonts_styling():
    with open(os.path.join(STUBS_DIR, "fonts_styling.json")) as f:
        return json.load(f)
