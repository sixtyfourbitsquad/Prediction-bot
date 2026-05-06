import asyncio
import logging
import random
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application

from app.engagement_engine.engine import random_engagement_message
from app.media_engine.engine import MediaEngine
from app.prediction_engine.engine import PredictionConfig, PredictionEngine, Signal
from app.services.message_factory import build_signal_message

logger = logging.getLogger(__name__)


class BotRuntime:
    def __init__(
        self,
        token: str,
        register_link: str,
        vip_link: str,
        prediction_config: PredictionConfig | None = None,
        template_bodies: list[str] | None = None,
        engagement_chance: float = 0.4,
        stickers_by_category: dict[str, list[str]] | None = None,
    ) -> None:
        self.app = Application.builder().token(token).build()
        self.register_link = register_link
        self.vip_link = vip_link
        self.prediction_engine = PredictionEngine(config=prediction_config)
        self.template_bodies = template_bodies or []
        self.engagement_chance = engagement_chance
        self.media_engine = MediaEngine()
        self.media_engine.load_defaults()
        self.media_engine.load_channel_pack(stickers_by_category or {})

    async def send_session_start(self, chat_id: str) -> None:
        await self.app.bot.send_message(chat_id=chat_id, text="⚡ AI Market Scanner Activated")
        await self._send_sticker(chat_id, "SESSION")

    async def send_session_end(self, chat_id: str) -> None:
        await self.app.bot.send_message(chat_id=chat_id, text="📉 Market volatility reduced. Session closed.")

    async def send_prediction(self, chat_id: str, signal: Signal | None = None) -> bool:
        await self._send_sticker(chat_id, "PRE_SIGNAL")
        if signal is None:
            signal = self.prediction_engine.build_signal()
        kb = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("🎮 REGISTER NOW", url=self.register_link)],
                [InlineKeyboardButton("📈 JOIN VIP", url=self.vip_link)],
            ]
        )
        await asyncio.sleep(random.uniform(0.8, 2.2))
        await self.app.bot.send_message(
            chat_id=chat_id,
            text=build_signal_message(signal, template_bodies=self.template_bodies),
            parse_mode="HTML",
            reply_markup=kb,
            disable_web_page_preview=True,
        )

        win = random.random() < self.prediction_engine.config.win_rate
        self.prediction_engine.register_result(win)
        if win:
            await self._send_sticker(chat_id, "WIN")
            await self.app.bot.send_message(chat_id=chat_id, text="✅ SIGNAL WIN CONFIRMED")
        else:
            await self._send_sticker(chat_id, "LOSS")
            await self.app.bot.send_message(chat_id=chat_id, text="❌ STOP-LOSS. NEXT SETUP LOADING.")

        if random.random() < self.engagement_chance:
            await self.app.bot.send_message(chat_id=chat_id, text=random_engagement_message())
        return win

    async def _send_sticker(self, chat_id: str, category: str) -> None:
        file_id = self.media_engine.pick(category)
        if file_id:
            try:
                await self.app.bot.send_sticker(chat_id=chat_id, sticker=file_id)
            except Exception as exc:
                logger.warning("Sticker send failed: %s", exc)
