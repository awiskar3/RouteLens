from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.api.auth import router as auth_router
from app.api.watchlists import router as watchlist_router
from app.api.incidents import router as incident_router
from app.api.investigations import router as investigation_router
from app.api.overview import router as overview_router
from app.api.topology import router as topology_router
from app.core.config import get_settings

settings = get_settings()
cors_origins = [settings.frontend_origin]
if settings.app_env != "production":
    cors_origins.extend(["http://localhost:3000", "http://127.0.0.1:3000"])
app = FastAPI(title="RouteLens API", version="0.1.0", description="Evidence-aware Internet routing intelligence API.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(set(cors_origins)),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["*"],
)
app.include_router(router)
app.include_router(auth_router)
app.include_router(watchlist_router)
app.include_router(incident_router)
app.include_router(investigation_router)
app.include_router(overview_router)
app.include_router(topology_router)
