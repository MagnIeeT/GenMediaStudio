from fastapi import APIRouter, HTTPException, Depends
from .. import models_service as ms
from .. import db
from google.cloud import firestore

router = APIRouter()


@router.post("/models/save/team/{team_id}", response_model=ms.ModelSaveSuccessResponse)
def save_model_route(
    team_id: str,
    request: ms.ModelSaveRequest,
    db_client: firestore.Client = Depends(db.get_db),
):
    """
    Saves a VTO model to Firestore for a specific team.
    """
    try:
        saved_model = ms.save_model(team_id, request, db_client)
        return ms.ModelSaveSuccessResponse(
            success=True, payload=ms.ModelSaveSuccessPayload(id=saved_model.id)
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save model: {str(e)}")


@router.get("/models/team/{team_id}", response_model=ms.AllModelsResponse)
def get_all_saved_models_route(
    team_id: str, db_client: firestore.Client = Depends(db.get_db)
):
    """
    Retrieves all saved VTO models for a specific team.
    """
    try:
        return ms.get_all_saved_models(team_id, db_client)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve models: {str(e)}"
        )
