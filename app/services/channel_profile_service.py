from dataclasses import dataclass
from datetime import time
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import ChannelAffiliateLink, ChannelSession, ChannelSetting, ChannelSticker, ChannelTemplate
from app.prediction_engine.engine import PredictionConfig


@dataclass
class ChannelProfile:
    sessions: list[tuple[time, time]]
    prediction_config: PredictionConfig
    template_bodies: list[str]
    register_link: str
    vip_link: str
    engagement_chance: float
    stickers_by_category: dict[str, list[str]]


def _parse_time(v: str) -> time:
    h, m = v.split(":")
    return time(int(h), int(m))


def load_channel_profile(db: Session, channel_id: int) -> ChannelProfile:
    session_rows = db.scalars(
        select(ChannelSession).where(ChannelSession.channel_id == channel_id, ChannelSession.is_enabled.is_(True))
    ).all()
    windows = [(_parse_time(s.start_time), _parse_time(s.end_time)) for s in session_rows]
    if not windows:
        windows = [
            (time(10, 0), time(10, 15)),
            (time(13, 0), time(13, 15)),
            (time(17, 0), time(17, 15)),
            (time(20, 0), time(20, 15)),
            (time(23, 0), time(23, 15)),
        ]

    settings_rows = db.scalars(select(ChannelSetting).where(ChannelSetting.channel_id == channel_id)).all()
    kv = {s.key: s.value for s in settings_rows}

    config = PredictionConfig(
        red_weight=int(kv.get("red_weight", 45)),
        green_weight=int(kv.get("green_weight", 45)),
        violet_weight=int(kv.get("violet_weight", 10)),
        min_interval_seconds=int(kv.get("min_interval_seconds", 45)),
        max_interval_seconds=int(kv.get("max_interval_seconds", 75)),
        min_confidence=float(kv.get("min_confidence", 72.0)),
        max_confidence=float(kv.get("max_confidence", 91.0)),
        rare_high_chance=float(kv.get("rare_high_chance", 0.10)),
        win_rate=float(kv.get("win_rate", 0.84)),
    )

    templates = db.scalars(
        select(ChannelTemplate).where(ChannelTemplate.channel_id == channel_id, ChannelTemplate.is_active.is_(True))
    ).all()
    links = db.scalar(select(ChannelAffiliateLink).where(ChannelAffiliateLink.channel_id == channel_id))
    stickers = db.scalars(select(ChannelSticker).where(ChannelSticker.channel_id == channel_id)).all()
    sticker_map: dict[str, list[str]] = {}
    for row in stickers:
        sticker_map.setdefault(row.category, []).append(row.file_id_or_path)

    return ChannelProfile(
        sessions=windows,
        prediction_config=config,
        template_bodies=[t.body_html for t in templates],
        register_link=links.register_link if links else "https://example.com/register",
        vip_link=links.vip_link if links else "https://example.com/vip",
        engagement_chance=float(kv.get("engagement_chance", 0.40)),
        stickers_by_category=sticker_map,
    )
