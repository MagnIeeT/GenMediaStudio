import os
import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from moviepy.video.io.VideoFileClip import VideoFileClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.audio.AudioClip import CompositeAudioClip
from moviepy.video.compositing.CompositeVideoClip import concatenate_videoclips
from moviepy.video.fx.CrossFadeIn import CrossFadeIn
from google.cloud import firestore, storage
from .gcs_utils import generate_public_url

MERGED_VIDEOS_FOLDER = "merged-videos"


class MediaMergeJob(BaseModel):
    id: str
    timestamp: datetime
    merged_video_uri: str
    merged_video_url: str
    input_video_uri: str
    input_video_url: str
    input_audio_uri: Optional[str] = None
    input_audio_url: Optional[str] = None
    input_music_uri: Optional[str] = None
    input_music_url: Optional[str] = None


def merge_media(
    team_id: str,
    video_gcs_uri: str,
    audio_gcs_uri: Optional[str],
    music_gcs_uri: Optional[str],
    db_client: firestore.Client,
) -> MediaMergeJob:
    """
    Merges video with optional audio and music, uploads the result to GCS,
    and saves the metadata to Firestore. The final duration is determined by the video.
    """
    gcs_client = storage.Client()
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set.")

    input_dir = "/tmp/input"
    output_dir = "/tmp/output"
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    local_video_path = f"{input_dir}/{uuid.uuid4()}.mp4"
    local_audio_path = f"{input_dir}/{uuid.uuid4()}.mp3" if audio_gcs_uri else None
    local_music_path = f"{input_dir}/{uuid.uuid4()}.wav" if music_gcs_uri else None
    local_output_path = f"{output_dir}/{uuid.uuid4()}.mp4"

    video_clip = None
    audio_clip = None
    music_clip = None

    try:
        _download_blob(gcs_client, video_gcs_uri, local_video_path)
        if audio_gcs_uri and local_audio_path:
            _download_blob(gcs_client, audio_gcs_uri, local_audio_path)
        if music_gcs_uri and local_music_path:
            _download_blob(gcs_client, music_gcs_uri, local_music_path)

        video_clip = VideoFileClip(local_video_path)
        final_duration = video_clip.duration

        audio_tracks = []
        if local_audio_path:
            audio_clip = AudioFileClip(local_audio_path)
            audio_tracks.append(audio_clip)
        if local_music_path:
            music_clip = AudioFileClip(local_music_path)
            audio_tracks.append(music_clip)

        if audio_tracks:
            new_audio = CompositeAudioClip(audio_tracks)
            video_clip.audio = new_audio

        video_clip = video_clip.with_duration(final_duration)

        video_clip.write_videofile(
            local_output_path, codec="libx264", audio_codec="aac"
        )

        merged_blob_name = f"{MERGED_VIDEOS_FOLDER}/{uuid.uuid4()}.mp4"
        bucket = gcs_client.bucket(bucket_name)
        blob = bucket.blob(merged_blob_name)
        blob.upload_from_filename(local_output_path)
        merged_gcs_uri = f"gs://{bucket_name}/{merged_blob_name}"

        job_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()

        merged_video_data = {
            "id": job_id,
            "timestamp": timestamp,
            "merged_video_uri": merged_gcs_uri,
            "input_video_uri": video_gcs_uri,
            "input_audio_uri": audio_gcs_uri,
            "input_music_uri": music_gcs_uri,
        }

        team_ref = db_client.collection("teams").document(team_id)
        team_ref.collection("merged_videos").document(job_id).set(merged_video_data)

        response_job = MediaMergeJob(
            id=job_id,
            timestamp=timestamp,
            merged_video_uri=merged_gcs_uri,
            merged_video_url=generate_public_url(bucket_name, merged_blob_name),
            input_video_uri=video_gcs_uri,
            input_video_url=_uri_to_public_url(video_gcs_uri),
            input_audio_uri=audio_gcs_uri,
            input_audio_url=_uri_to_public_url(audio_gcs_uri)
            if audio_gcs_uri
            else None,
            input_music_uri=music_gcs_uri,
            input_music_url=_uri_to_public_url(music_gcs_uri)
            if music_gcs_uri
            else None,
        )

        return response_job

    finally:
        if video_clip:
            video_clip.close()
        if audio_clip:
            audio_clip.close()
        if music_clip:
            music_clip.close()

        for path in [
            local_video_path,
            local_audio_path,
            local_music_path,
            local_output_path,
        ]:
            if path and os.path.exists(path):
                os.remove(path)


STITCHED_VIDEOS_FOLDER = "stitched-videos"


class VideoStitchJob(BaseModel):
    id: str
    timestamp: datetime
    stitched_video_uri: str
    stitched_video_url: str
    input_video_uris: list[str]
    input_video_urls: list[str]
    transition: Optional[str] = None
    transition_duration: Optional[float] = None


def stitch_videos(
    team_id: str,
    video_gcs_uris: list[str],
    transition: Optional[str],
    transition_duration: Optional[float],
    db_client: firestore.Client,
) -> VideoStitchJob:
    if len(video_gcs_uris) < 2:
        raise ValueError("At least two videos are required for stitching.")

    if transition and transition not in ["crossfade"]:
        raise ValueError(
            "Unsupported transition. Currently, only 'crossfade' is supported."
        )

    gcs_client = storage.Client()
    bucket_name = os.environ.get("GCS_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("GCS_BUCKET_NAME environment variable not set.")

    input_dir = "/tmp/input"
    output_dir = "/tmp/output"
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    local_video_paths = [f"{input_dir}/{uuid.uuid4()}.mp4" for _ in video_gcs_uris]
    local_output_path = f"{output_dir}/{uuid.uuid4()}.mp4"

    clips = []
    try:
        for uri, path in zip(video_gcs_uris, local_video_paths):
            _download_blob(gcs_client, uri, path)
            clips.append(VideoFileClip(path))

        if transition == "crossfade":
            transition_duration = transition_duration or 1.0
            effect = CrossFadeIn(duration=transition_duration)

            clips_to_concatenate = [clips[0]]
            for clip in clips[1:]:
                clips_to_concatenate.append(clip.with_effects([effect]))

            final_clip = concatenate_videoclips(
                clips_to_concatenate, padding=-transition_duration, method="compose"
            )
        else:
            final_clip = concatenate_videoclips(clips)

        final_clip.write_videofile(
            local_output_path, codec="libx264", audio_codec="aac"
        )

        stitched_blob_name = f"{STITCHED_VIDEOS_FOLDER}/{uuid.uuid4()}-stitched.mp4"
        bucket = gcs_client.bucket(bucket_name)
        blob = bucket.blob(stitched_blob_name)
        blob.upload_from_filename(local_output_path)
        stitched_gcs_uri = f"gs://{bucket_name}/{stitched_blob_name}"

        job_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()

        stitch_job_data = {
            "id": job_id,
            "timestamp": timestamp,
            "stitched_video_uri": stitched_gcs_uri,
            "input_video_uris": video_gcs_uris,
            "transition": transition,
            "transition_duration": transition_duration,
        }
        team_ref = db_client.collection("teams").document(team_id)
        team_ref.collection("stitches").document(job_id).set(stitch_job_data)

        response = VideoStitchJob(
            id=job_id,
            timestamp=timestamp,
            stitched_video_uri=stitched_gcs_uri,
            stitched_video_url=generate_public_url(bucket_name, stitched_blob_name),
            input_video_uris=video_gcs_uris,
            input_video_urls=[_uri_to_public_url(uri) for uri in video_gcs_uris],
            transition=transition,
            transition_duration=transition_duration,
        )
        for clip in clips:
            clip.close()
        for path in local_video_paths:
            if os.path.exists(path):
                os.remove(path)
        if os.path.exists(local_output_path):
            os.remove(local_output_path)

        return response

    except Exception as e:
        for clip in clips:
            clip.close()
        for path in local_video_paths:
            if os.path.exists(path):
                os.remove(path)
        if os.path.exists(local_output_path):
            os.remove(local_output_path)
        raise e


def get_all_merged_videos(
    team_id: str, db_client: firestore.Client
) -> list[MediaMergeJob]:
    """
    Retrieves all merged video jobs for a specific team from Firestore.
    """
    team_ref = db_client.collection("teams").document(team_id)
    merged_videos_ref = team_ref.collection("merged_videos").order_by(
        "timestamp", direction=firestore.Query.DESCENDING
    )

    results = []
    for doc in merged_videos_ref.stream():
        data = doc.to_dict()
        # bucket_name = os.environ.get("GCS_BUCKET_NAME")

        job = MediaMergeJob(
            id=data.get("id"),
            timestamp=data.get("timestamp"),
            merged_video_uri=data.get("merged_video_uri"),
            merged_video_url=_uri_to_public_url(data.get("merged_video_uri")),
            input_video_uri=data.get("input_video_uri"),
            input_video_url=_uri_to_public_url(data.get("input_video_uri")),
            input_audio_uri=data.get("input_audio_uri"),
            input_audio_url=_uri_to_public_url(data.get("input_audio_uri")),
            input_music_uri=data.get("input_music_uri"),
            input_music_url=_uri_to_public_url(data.get("input_music_uri")),
        )
        results.append(job)
    return results


def get_merged_video(
    team_id: str, job_id: str, db_client: firestore.Client
) -> MediaMergeJob | None:
    """
    Retrieves a specific merged video job from Firestore.
    """
    team_ref = db_client.collection("teams").document(team_id)
    job_ref = team_ref.collection("merged_videos").document(job_id)
    doc = job_ref.get()

    if not doc.exists:
        return None

    data = doc.to_dict()
    job = MediaMergeJob(
        id=data.get("id"),
        timestamp=data.get("timestamp"),
        merged_video_uri=data.get("merged_video_uri"),
        merged_video_url=_uri_to_public_url(data.get("merged_video_uri")),
        input_video_uri=data.get("input_video_uri"),
        input_video_url=_uri_to_public_url(data.get("input_video_uri")),
        input_audio_uri=data.get("input_audio_uri"),
        input_audio_url=_uri_to_public_url(data.get("input_audio_uri")),
        input_music_uri=data.get("input_music_uri"),
        input_music_url=_uri_to_public_url(data.get("input_music_uri")),
    )
    return job


def _download_blob(
    gcs_client: storage.Client, gcs_uri: str, destination_file_name: str
):
    """Downloads a blob from GCS."""
    if not gcs_uri.startswith("gs://"):
        raise ValueError("Invalid GCS URI. Must start with 'gs://'")

    bucket_name, blob_name = gcs_uri[5:].split("/", 1)
    bucket = gcs_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)
    blob.download_to_filename(destination_file_name)


def _uri_to_public_url(gcs_uri: str) -> str | None:
    """Converts a GCS URI to a public URL."""
    if not gcs_uri or not gcs_uri.startswith("gs://"):
        return None
    bucket_name, blob_name = gcs_uri[5:].split("/", 1)
    return generate_public_url(bucket_name, blob_name)
