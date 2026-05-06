from fastapi import APIRouter, Depends
from app.api.deps import get_current_admin
from app.core.config import get_settings

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
def get_runtime_settings(_=Depends(get_current_admin)):
    s = get_settings()
    return {
        "app_name": s.APP_NAME,
        "environment": s.ENVIRONMENT,
        "timezone": s.DEFAULT_TIMEZONE,
        "rate_limit": s.RATE_LIMIT,
    }
