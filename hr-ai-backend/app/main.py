from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
import logging
import os
from app.api.v1 import api_router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.models.user import User, Role
from app.services import user_service

logger = logging.getLogger(__name__)


def _bootstrap_admin() -> None:
    """Runs synchronously to ensure admin exists and has correct role."""
    try:
        with SessionLocal() as db:
            # 1. Find the user
            user = db.scalar(select(User).where(User.email == settings.FIRST_ADMIN_EMAIL))
            
            if not user:
                # 2. Create if missing
                logger.info("Creating new admin user...")
                user_service.create_user(
                    db, 
                    settings.FIRST_ADMIN_EMAIL, 
                    settings.FIRST_ADMIN_PASSWORD, 
                    "System Admin", 
                    Role.admin
                )
                logger.info("✅ Bootstrap admin created")
            else:
                # 3. ✅ CRITICAL FIX: Force-update the role to 'admin' even if it exists
                if user.role != Role.admin:
                    logger.info(f"🔄 Updating role for {user.email} from {user.role} to admin")
                    user.role = Role.admin
                    db.commit()
                else:
                    logger.info("✅ Admin role already correct")
                    
    except Exception as e:
        logger.error(f"❌ Bootstrap admin failed: {e}")


@asynccontextmanager
async def lifespan(_: FastAPI):
    """FastAPI lifespan handler."""
    logger.info(">>> Starting up...")
    try:
        # Create all tables (safe to run multiple times)
        Base.metadata.create_all(bind=engine)
        logger.info(">>> Database tables ready")
        
        # Ensure the super-admin account exists and has the right permissions
        _bootstrap_admin()
    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")
    
    yield
    
    logger.info(">>> Shutting down...")


app = FastAPI(title=settings.APP_NAME, version="0.1.0", lifespan=lifespan)

# ✅ FIXED: Dynamic CORS for all Vercel previews + production + localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://hrmsai-mocha.vercel.app",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app$",  # Matches ALL Vercel preview URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ This line attaches all the routes from router.py to the app
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "env": settings.ENV}


# Force root logger to DEBUG level regardless of env var
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]  # Ensures output goes to stdout/stderr
)

# Explicitly set email service logger to DEBUG
logging.getLogger("app.services.email_service").setLevel(logging.DEBUG)