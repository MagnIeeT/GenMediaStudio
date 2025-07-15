from fastapi import Depends
from google.cloud import firestore
import os


def get_db():
    project_id = os.environ.get("GCP_PROJECT_ID")
    if not project_id:
        raise ValueError("GCP_PROJECT_ID environment variable is not set.")
    db = firestore.Client(project=project_id)
    try:
        yield db
    finally:
        db.close()


def get_brand_kits_collection(
    team_id: str, db: firestore.Client = Depends(get_db)
):
    return db.collection("teams").document(team_id).collection("brand_kits")
