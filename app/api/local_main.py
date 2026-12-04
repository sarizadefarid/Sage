from fastapi import FastAPI

from app.api import local_media

app = FastAPI(title="Sage Local Media API")

app.include_router(local_media.router, prefix="/media")