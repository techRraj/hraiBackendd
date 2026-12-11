# backend/app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
import logging

from app.api.v1 import api_router # ✅ This import relies on __init__.py
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.models.user import User, Role
from app.services import user_service

logger = logging.getLogger(__name__)
# backend/app/main.py
def _bootstrap_admin() -> None:
    try:
        with SessionLocal() as db:
            user = db.scalar(select(User).where(User.email == settings.FIRST_ADMIN_EMAIL))
            
            if not user:
                logger.info("Creating new admin user...")
                user_service.create_user(
                    db, 
                    settings.FIRST_ADMIN_EMAIL, 
                    settings.FIRST_ADMIN_PASSWORD, 
                    "System Admin", 
                    Role.admin
                )
            else:
                # ✅ Force update the role to ensure it's never NULL
                if user.role != Role.admin:
                    logger.info(f"Updating role for {user.email} to admin")
                    user.role = Role.admin
                    db.commit()
                    
            logger.info("✅ Admin check complete")
    except Exception as e:
        logger.error(f"❌ Bootstrap admin failed: {e}")
        import traceback
        traceback.print_exc() # This will show the exact error in Render logs

@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info(">>> Starting up...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info(">>> Database tables ready")
        _bootstrap_admin()
    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")
    yield

app = FastAPI(title=settings.APP_NAME, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://hrmsai-mocha.vercel.app"],
    allow_origin_regex=r"https://.*\.vercel\.app$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ This line attaches all the routes from router.py to the app
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "env": settings.ENV}