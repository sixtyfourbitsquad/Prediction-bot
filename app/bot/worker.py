import asyncio
from sqlalchemy import select

from app.bot.runtime import BotRuntime
from app.database.session import SessionLocal
from app.models.entities import BotConfig, Channel
from app.scheduler.session_scheduler import SessionScheduler
from app.services.channel_profile_service import load_channel_profile


class ChannelTaskManager:
    def __init__(self) -> None:
        self.schedulers: dict[int, SessionScheduler] = {}

    async def sync_channels(self) -> None:
        with SessionLocal() as db:
            active_channels = db.scalars(select(Channel).where(Channel.is_active.is_(True))).all()
            active_ids = {c.id for c in active_channels}
            stale_ids = set(self.schedulers.keys()) - active_ids
            for channel_id in stale_ids:
                await self.schedulers[channel_id].stop()
                del self.schedulers[channel_id]

            for ch in active_channels:
                if ch.id in self.schedulers:
                    continue
                bot = db.scalar(select(BotConfig).where(BotConfig.id == ch.bot_id, BotConfig.is_active.is_(True)))
                if not bot:
                    continue
                profile = load_channel_profile(db, channel_id=ch.id)
                runtime = BotRuntime(
                    token=bot.token,
                    register_link=profile.register_link,
                    vip_link=profile.vip_link,
                    prediction_config=profile.prediction_config,
                    template_bodies=profile.template_bodies,
                    engagement_chance=profile.engagement_chance,
                    stickers_by_category=profile.stickers_by_category,
                )
                scheduler = SessionScheduler(
                    runtime=runtime,
                    channel_id=ch.id,
                    telegram_chat_id=ch.telegram_chat_id,
                    timezone=ch.timezone,
                    windows=profile.sessions,
                )
                scheduler.start()
                self.schedulers[ch.id] = scheduler


async def boot_workers() -> None:
    manager = ChannelTaskManager()
    while True:
        await manager.sync_channels()
        await asyncio.sleep(15)


if __name__ == "__main__":
    asyncio.run(boot_workers())
