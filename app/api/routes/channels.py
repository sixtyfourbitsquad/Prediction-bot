from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.database.session import get_db
from app.models.entities import Channel, ChannelAffiliateLink, ChannelSession, ChannelSetting, ChannelSticker, ChannelTemplate
from app.schemas.common import ChannelCreate, ChannelSessionCreate, ChannelSettingUpsert, ChannelUpdate

router = APIRouter(prefix="/channels", tags=["channels"])


@router.get("")
def list_channels(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    channels = db.scalars(select(Channel)).all()
    return channels


@router.post("")
def create_channel(payload: ChannelCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    ch = Channel(**payload.model_dump())
    db.add(ch)
    db.flush()
    db.add(
        ChannelAffiliateLink(
            channel_id=ch.id,
            register_link="https://example.com/register",
            vip_link="https://example.com/vip",
            fallback_link="https://example.com",
        )
    )
    db.commit()
    db.refresh(ch)
    return ch


@router.patch("/{channel_id}")
def update_channel(channel_id: int, payload: ChannelUpdate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    ch = db.scalar(select(Channel).where(Channel.id == channel_id))
    if not ch:
        raise HTTPException(status_code=404, detail="Channel not found")
    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(ch, key, value)
    db.commit()
    db.refresh(ch)
    return ch


@router.delete("/{channel_id}")
def delete_channel(channel_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    ch = db.scalar(select(Channel).where(Channel.id == channel_id))
    if not ch:
        raise HTTPException(status_code=404, detail="Channel not found")
    db.delete(ch)
    db.commit()
    return {"status": "deleted"}


@router.post("/sessions")
def add_channel_session(payload: ChannelSessionCreate, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    row = ChannelSession(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/{channel_id}/sessions")
def get_channel_sessions(channel_id: int, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    return db.scalars(select(ChannelSession).where(ChannelSession.channel_id == channel_id)).all()


@router.post("/settings")
def upsert_channel_setting(payload: ChannelSettingUpsert, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    row = db.scalar(
        select(ChannelSetting).where(ChannelSetting.channel_id == payload.channel_id, ChannelSetting.key == payload.key)
    )
    if not row:
        row = ChannelSetting(channel_id=payload.channel_id, key=payload.key, value=payload.value)
        db.add(row)
    else:
        row.value = payload.value
    db.commit()
    db.refresh(row)
    return row


@router.post("/{channel_id}/affiliate-links")
def upsert_channel_links(
    channel_id: int, register_link: str, vip_link: str, fallback_link: str | None = None, db: Session = Depends(get_db), _=Depends(get_current_admin)
):
    row = db.scalar(select(ChannelAffiliateLink).where(ChannelAffiliateLink.channel_id == channel_id))
    if not row:
        row = ChannelAffiliateLink(
            channel_id=channel_id, register_link=register_link, vip_link=vip_link, fallback_link=fallback_link
        )
        db.add(row)
    else:
        row.register_link = register_link
        row.vip_link = vip_link
        row.fallback_link = fallback_link
    db.commit()
    return row


@router.post("/{channel_id}/templates")
def add_template(channel_id: int, name: str, body_html: str, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    row = ChannelTemplate(channel_id=channel_id, name=name, body_html=body_html, is_active=True)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.post("/{channel_id}/stickers")
def add_sticker(
    channel_id: int,
    category: str,
    media_type: str,
    file_id_or_path: str,
    db: Session = Depends(get_db),
    _=Depends(get_current_admin),
):
    row = ChannelSticker(channel_id=channel_id, category=category, media_type=media_type, file_id_or_path=file_id_or_path)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
