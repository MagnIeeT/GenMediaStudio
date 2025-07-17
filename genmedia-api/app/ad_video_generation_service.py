import asyncio
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from google.cloud import firestore
import os
from enum import Enum

from .video_generation import (
    generate_video,
    VideoGenerationRequest,
    VideoGenerationJobResponse,
    check_and_update_job_status,
)
from .audio_generation_service import (
    create_audio_generation_job,
    AudioGenerationRequest,
    get_audio_job,
    AudioGenerationJobResponse,
)
from .scene_generation_service import Scene


class VideoModelEnum(str, Enum):
    VEO_2 = "veo-2.0-generate-001"
    VEO_3 = "veo-3.0-generate-preview"


class AdVideoSceneResponse(BaseModel):
    scene_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    video_job_id: Optional[str] = None
    audio_job_id: Optional[str] = None
    text_to_speech_job_id: Optional[str] = None


class AdVideoGenerationRequest(BaseModel):
    scenes: List[Scene]
    aspect_ratio: str = "16:9"
    person_generation: str = "allow_all"
    model: VideoModelEnum = VideoModelEnum.VEO_3
    generate_audio: bool = True
    tts_style: str = "formal"
    input_image_mime_type: Optional[str] = "image/png"


class AdVideoGenerationResponse(BaseModel):
    ad_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scene_responses: List[AdVideoSceneResponse]


def _get_ad_scenes_collection(db: firestore.Client, team_id: str):
    return db.collection("teams").document(team_id).collection("ad_scenes")


async def generate_ad_video_from_scenes(
    team_id: str, request: AdVideoGenerationRequest, db: firestore.Client
) -> AdVideoGenerationResponse:
    """
    Generates all jobs for each scene in parallel and stores them in Firestore.
    """
    ad_id = str(uuid.uuid4())
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set.")

    scene_job_map = {}  # To map scene_id to its job objects

    tasks = []
    for scene in request.scenes:
        scene_id = str(uuid.uuid4())
        scene_job_map[scene_id] = {"scene": scene}

        # --- Create Video Job Task ---
        video_req = VideoGenerationRequest(
            prompt=scene.video_prompt,
            aspect_ratio=request.aspect_ratio,
            person_generation=request.person_generation,
            model=request.model.value,
            generate_audio=request.generate_audio,
        )
        if scene.generated_image:
            video_req.input_image_gcs_uri = scene.generated_image.gcs_uri
            video_req.input_image_mime_type = request.input_image_mime_type

        tasks.append(
            asyncio.to_thread(generate_video, team_id=team_id, request=video_req)
        )

        # --- Create Narration Job Task ---
        if scene.audio_narration:
            audio_req = AudioGenerationRequest(
                prompt=scene.audio_narration, style=request.tts_style
            )
            tasks.append(
                asyncio.to_thread(
                    create_audio_generation_job,
                    team_id=team_id,
                    request=audio_req,
                    bucket_name=bucket_name,
                    db=db,
                    is_music=False,
                )
            )
        else:
            tasks.append(asyncio.to_thread(lambda: None))  # Placeholder

        # --- Create Music Job Task ---
        if scene.music_description:
            audio_req = AudioGenerationRequest(prompt=scene.music_description)
            tasks.append(
                asyncio.to_thread(
                    create_audio_generation_job,
                    team_id=team_id,
                    request=audio_req,
                    bucket_name=bucket_name,
                    db=db,
                    is_music=True,
                )
            )
        else:
            tasks.append(asyncio.to_thread(lambda: None))  # Placeholder

    results = await asyncio.gather(*tasks)

    # --- Process results and create scene documents ---
    scene_responses = []
    scene_ids = list(scene_job_map.keys())

    for i in range(len(scene_ids)):
        scene_id = scene_ids[i]
        video_job = results[i * 3]
        narration_job = results[i * 3 + 1]
        music_job = results[i * 3 + 2]

        scene_data = {
            "id": scene_id,
            "ad_id": ad_id,
            "video_job_id": video_job.id if video_job else None,
            "narration_job_id": narration_job.id if narration_job else None,
            "music_job_id": music_job.id if music_job else None,
            "created_at": firestore.SERVER_TIMESTAMP,
        }
        _get_ad_scenes_collection(db, team_id).document(scene_id).set(scene_data)

        scene_responses.append(
            AdVideoSceneResponse(
                scene_id=scene_id,
                video_job_id=scene_data["video_job_id"],
                audio_job_id=scene_data["music_job_id"],
                text_to_speech_job_id=scene_data["narration_job_id"],
            )
        )

    return AdVideoGenerationResponse(ad_id=ad_id, scene_responses=scene_responses)


class AdVideoStatusResponse(BaseModel):
    scene_id: str
    video_job: Optional[VideoGenerationJobResponse] = None
    music_job: Optional[AudioGenerationJobResponse] = None
    narration_job: Optional[AudioGenerationJobResponse] = None


def get_ad_video_status(
    team_id: str, scene_id: str, db: firestore.Client
) -> AdVideoStatusResponse:
    """
    Gets the consolidated status of all jobs for a given ad scene.
    """
    scene_doc = _get_ad_scenes_collection(db, team_id).document(scene_id).get()
    if not scene_doc.exists:
        raise ValueError(f"Scene with ID {scene_id} not found for team {team_id}")

    scene_data = scene_doc.to_dict()

    video_job = None
    if scene_data.get("video_job_id"):
        video_job = check_and_update_job_status(team_id, scene_data["video_job_id"])

    music_job = None
    if scene_data.get("music_job_id"):
        music_job = get_audio_job(team_id, scene_data["music_job_id"], db)

    narration_job = None
    if scene_data.get("narration_job_id"):
        narration_job = get_audio_job(team_id, scene_data["narration_job_id"], db)

    return AdVideoStatusResponse(
        scene_id=scene_id,
        video_job=video_job,
        music_job=music_job,
        narration_job=narration_job,
    )


def get_full_ad_status(
    team_id: str, ad_id: str, db: firestore.Client
) -> List[AdVideoStatusResponse]:
    """
    Gets the consolidated status of all scenes for a given ad.
    """
    ad_scenes_collection = _get_ad_scenes_collection(db, team_id)
    query = ad_scenes_collection.where("ad_id", "==", ad_id)
    scene_docs = query.stream()

    status_responses = []
    for scene_doc in scene_docs:
        scene_id = scene_doc.id
        status = get_ad_video_status(team_id, scene_id, db)
        status_responses.append(status)

    return status_responses
