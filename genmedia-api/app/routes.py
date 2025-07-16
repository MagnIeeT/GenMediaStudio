from fastapi import APIRouter
from .routers import (
    image,
    audio,
    brand_kit,
    virtual_try_on,
    product_photoshoot,
    ad_generation,
    video_generation,
    product_recontextualization,
    scene_generation,
    models,
    media_merge,
    ad_video_generation,
)

router = APIRouter()


@router.get("/")
def home():
    return {"message": "Welcome to the GenMedia API!"}


router.include_router(image.router, tags=["image-generation"])
router.include_router(audio.router, tags=["audio-generation"])
router.include_router(brand_kit.router, tags=["brand-kit"])
router.include_router(virtual_try_on.router, tags=["virtual-try-on"])
router.include_router(product_photoshoot.router, tags=["product-photoshoot"])
router.include_router(ad_generation.router, tags=["ad-generation"])
router.include_router(video_generation.router, tags=["video-generation"])
router.include_router(
    product_recontextualization.router,
    tags=["product-recontextualization"],
)
router.include_router(scene_generation.router, tags=["scene-generation"])
router.include_router(models.router, tags=["models"])
router.include_router(media_merge.router, tags=["media-merge"])
router.include_router(ad_video_generation.router, tags=["ad-video-generation"])
