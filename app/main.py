from contextlib import asynccontextmanager
from datetime import date
from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.routes import auth, channels, ops, predictions, settings
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.security import hash_password
from app.database.session import Base, SessionLocal, engine, get_db
from app.models.entities import Admin, Channel, Prediction

settings_obj = get_settings()
configure_logging(settings_obj.LOG_LEVEL)
templates = Jinja2Templates(directory="app/admin_panel/templates")
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        existing = db.scalar(select(Admin).where(Admin.username == settings_obj.ADMIN_DEFAULT_USERNAME))
        if not existing:
            db.add(
                Admin(
                    username=settings_obj.ADMIN_DEFAULT_USERNAME,
                    password_hash=hash_password(settings_obj.ADMIN_DEFAULT_PASSWORD),
                    role="superadmin",
                )
            )
            db.commit()
    yield


app = FastAPI(title=settings_obj.APP_NAME, lifespan=lifespan)
app.state.limiter = limiter
app.include_router(auth.router, prefix=settings_obj.API_PREFIX)
app.include_router(channels.router, prefix=settings_obj.API_PREFIX)
app.include_router(predictions.router, prefix=settings_obj.API_PREFIX)
app.include_router(settings.router, prefix=settings_obj.API_PREFIX)
app.include_router(ops.router, prefix=settings_obj.API_PREFIX)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    today = date.today().strftime("%Y-%m-%d")
    preds = db.scalars(select(Prediction).order_by(Prediction.id.desc()).limit(20)).all()
    channels = db.scalar(select(func.count()).select_from(Channel)) or 0
    wins = db.scalar(select(func.count()).select_from(Prediction).where(Prediction.result == "WIN")) or 0
    total = db.scalar(select(func.count()).select_from(Prediction)) or 1
    stats = {
        "channels": channels,
        "predictions": total,
        "wins": wins,
        "accuracy": round((wins / total) * 100, 1),
        "date": today,
    }
    return templates.TemplateResponse("dashboard.html", {"request": request, "stats": stats, "recent": preds})
