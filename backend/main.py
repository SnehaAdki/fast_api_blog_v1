from fastapi import FastAPI
from core.config import settings
from apis.base import api_router
from apps.base import app_router
from fastapi.staticfiles import StaticFiles

# from db.session import engine
# from db.base import Base

# def create_tables():
#     Base.metadata.create_all(bind=engine)

def include_router(app):
    app.include_router(api_router)
    app.include_router(app_router)

def configure_staticfile(app):
    app.mount("/static",StaticFiles(directory="static"), name="static")


def start_application():
    app = FastAPI(title=settings.PROJECT_TITLE,version=settings.PROJECT_VERSION)
    include_router(app)
    # create_tables()
    configure_staticfile(app)
    return app


app = start_application()

# @app.get("/")
# def hello():
#     return {'msg':"Hellow FastAPI"}