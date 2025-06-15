from fastapi import APIRouter
import json
import os

router = APIRouter(
    prefix="/image-generation",
    tags=["image-generation"],
)

STUBS_DIR = os.path.join(os.path.dirname(__file__), "..", "stubs")

@router.post("/product-shots")
def generate_product_shots():
    with open(os.path.join(STUBS_DIR, "product_shots.json")) as f:
        return json.load(f)
