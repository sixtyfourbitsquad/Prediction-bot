from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.database.session import get_db
from app.models.entities import (
    Broadcast,
    ChannelAffiliateLink,
    ChannelSession,
    ChannelSticker,
    ChannelTemplate,
    EngagementPost,
    LogEntry,
)

router = APIRouter(prefix="/ops", tags=["ops"])


@router.get("/sessions")
def list_sessions(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return db.scalars(select(ChannelSession)).all()


@router.get("/templates")
def list_templates(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return db.scalars(select(ChannelTemplate)).all()


@router.get("/stickers")
def list_stickers(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return db.scalars(select(ChannelSticker)).all()


@router.get("/affiliate-links")
def list_affiliate_links(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return db.scalars(select(ChannelAffiliateLink)).all()


@router.post("/broadcast")
def create_broadcast(channel_id: int, message: str, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    item = Broadcast(channel_id=channel_id, message=message)
    db.add(item)
    db.commit()
    return {"status": "queued"}


@router.get("/engagement")
def list_engagement(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return db.scalars(select(EngagementPost).order_by(EngagementPost.id.desc()).limit(100)).all()


@router.get("/logs")
def list_logs(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return db.scalars(select(LogEntry).order_by(LogEntry.id.desc()).limit(200)).all()
