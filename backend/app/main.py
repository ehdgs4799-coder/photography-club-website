from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_cors_origins
from app.routes.about import admin_router as admin_about_router
from app.routes.about import public_router as public_about_router
from app.routes.activities import admin_router as admin_activities_router
from app.routes.activities import public_router as public_activities_router
from app.routes.admin import router as admin_router
from app.routes.exhibitions import admin_router as admin_exhibitions_router
from app.routes.exhibitions import public_router as public_exhibitions_router
from app.routes.photos import admin_router as admin_photos_router
from app.routes.photos import public_router as public_photos_router
from app.routes.schedule import router as schedule_router

app = FastAPI(title="IPZA API")
cors_origins = get_cors_origins()
if cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
app.include_router(schedule_router)
app.include_router(public_about_router)
app.include_router(admin_about_router)
app.include_router(admin_router)
app.include_router(public_exhibitions_router)
app.include_router(admin_exhibitions_router)
app.include_router(public_photos_router)
app.include_router(admin_photos_router)
app.include_router(public_activities_router)
app.include_router(admin_activities_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
