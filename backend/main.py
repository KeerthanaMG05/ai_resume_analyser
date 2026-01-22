from contextlib import asynccontextmanager
from typing import Tuple

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api import analysis, auth, resumes
from core.config import settings
from core.database import SessionLocal, init_db
from core.security import decode_token
from models.subscription import Subscription, SubscriptionStatus
from routes import subscription

PREMIUM_FEATURE_PATHS: set[Tuple[str, str]] = {
    ("POST", "/analysis/fetch-job-description"),
    ("POST", "/analysis/interview-questions"),
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown (if needed in the future)


def create_application() -> FastAPI:
    app = FastAPI(
        title="AI Resume Analyzer",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins or ["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/auth", tags=["auth"])
    app.include_router(resumes.router, prefix="/resumes", tags=["resumes"])
    app.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
    app.include_router(subscription.router, prefix="/subscription", tags=["subscription"])

    @app.middleware("http")
    async def subscription_middleware(request: Request, call_next):
        request.state.subscription = {
            "plan_type": SubscriptionStatus.FREE.value,
            "status": SubscriptionStatus.FREE.value,
            "is_premium": False,
            "expires_at": None,
        }

        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.lower().startswith("bearer "):
            token = auth_header.split(" ", 1)[1]
            try:
                payload = decode_token(token)
                user_id = payload.get("sub")
                if user_id:
                    db = SessionLocal()
                    try:
                        record = (
                            db.query(Subscription)
                            .filter(Subscription.user_id == int(user_id))
                            .first()
                        )
                        if record:
                            is_premium = record.is_active()
                            request.state.subscription = {
                                "plan_type": record.plan_type.value,
                                "status": record.status.value,
                                "is_premium": is_premium,
                                "expires_at": record.expires_at.isoformat() if record.expires_at else None,
                            }
                    finally:
                        db.close()
            except Exception:
                pass

        if (request.method.upper(), request.url.path) in PREMIUM_FEATURE_PATHS:
            if not request.state.subscription["is_premium"]:
                return JSONResponse(
                    status_code=status.HTTP_402_PAYMENT_REQUIRED,
                    content={"detail": "A premium subscription is required for this feature."},
                )

        response = await call_next(request)
        return response

    @app.get("/")
    async def root():
        return JSONResponse({
            "message": "AI Resume Analyzer API",
            "version": "1.0.0",
            "docs": "/docs",
            "endpoints": {
                "auth": "/auth",
                "resumes": "/resumes",
                "analysis": "/analysis",
                "subscription": "/subscription",
            }
        })

    return app


app = create_application()

