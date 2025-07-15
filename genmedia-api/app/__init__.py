from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import router
from . import brand_kit as bk  # noqa: F401
import os
from dotenv import load_dotenv

load_dotenv()


def create_app():
    # bk.init_db()  # Initialize the database
    app = FastAPI()

    frontend_url = os.getenv("FRONTEND_URL")

    origins = [
        "http://localhost:3000",  # Frontend dev server
    ]
    if frontend_url:
        origins.append(frontend_url)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router)
    return app
