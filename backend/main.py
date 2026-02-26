from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from settings import get_settings

# Routers
from modules.auth.router import router as auth_router
# (sẽ include thêm sau)
from modules.projects.router import router as project_router
from modules.projects.member_router import router as project_member_router
from modules.assets.router import router as asset_router
from modules.locations.router import router as location_router
# from modules.warranty.router import router as warranty_router
from modules.telemetry.router import router as telemetry_router
from modules.users.router import router as user_router

settings = get_settings()

# ==================================================
# APP INIT
# ==================================================

app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG,
)

# ==================================================
# CORS
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOW_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# ==================================================
# ROUTERS
# ==================================================

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Auth"],
)

# --- Enable dần khi làm tiếp ---
app.include_router(project_router)
app.include_router(asset_router, tags=["Assets"])
# app.include_router(warranty_router, prefix="/warranty", tags=["Warranty"])
app.include_router(telemetry_router, tags=["Telemetry"])
app.include_router(location_router)
app.include_router(user_router)
app.include_router(project_member_router)

# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "env": settings.ENV,
    }