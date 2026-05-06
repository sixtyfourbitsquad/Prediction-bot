import contextlib
import asyncio
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.bot.runtime import BotRuntime
from app.database.session import SessionLocal
from app.models.entities import ChannelAnalytics, Prediction
from sqlalchemy import select


class SessionScheduler:
    def __init__(
        self,
        runtime: BotRuntime,
        channel_id: int,
        telegram_chat_id: str,
        timezone: str,
        windows: list[tuple[time, time]],
    ) -> None:
        self.runtime = runtime
        self.channel_id = channel_id
        self.telegram_chat_id = telegram_chat_id
        self.tz = ZoneInfo(timezone)
        self.windows = windows
        self._active_window_task: asyncio.Task | None = None
        self._runner_task: asyncio.Task | None = None
        self._stop_event = asyncio.Event()

    def start(self) -> None:
        self._runner_task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self._stop_event.set()
        if self._runner_task:
            self._runner_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._runner_task
        if self._active_window_task:
            self._active_window_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._active_window_task

    async def _run(self) -> None:
        while not self._stop_event.is_set():
            now = datetime.now(self.tz)
            target = self._next_start(now)
            wait_seconds = max(0.0, (target - now).total_seconds())
            await asyncio.sleep(wait_seconds)
            if self._stop_event.is_set():
                break
            self._active_window_task = asyncio.create_task(self._run_window_for(target))
            await self._active_window_task

    def _next_start(self, now: datetime) -> datetime:
        candidates = []
        for start_t, _ in self.windows:
            candidate = datetime.combine(now.date(), start_t, tzinfo=self.tz)
            if candidate <= now:
                candidate += timedelta(days=1)
            candidates.append(candidate)
        return min(candidates)

    async def _run_window_for(self, start_dt: datetime) -> None:
        end_time = None
        for start_t, end_t in self.windows:
            if start_t.hour == start_dt.hour and start_t.minute == start_dt.minute:
                end_time = end_t
                break
        if end_time is None:
            return

        end_dt = datetime.combine(start_dt.date(), end_time, tzinfo=self.tz)
        if end_dt <= start_dt:
            end_dt += timedelta(days=1)

        await self.runtime.send_session_start(self.telegram_chat_id)
        while datetime.now(self.tz) < end_dt and not self._stop_event.is_set():
            signal = self.runtime.prediction_engine.build_signal()
            win = await self.runtime.send_prediction(self.telegram_chat_id, signal=signal)
            self._persist_prediction(signal.period, signal.prediction_type, signal.bet_size, signal.confidence, win)
            await asyncio.sleep(signal.next_interval_seconds)
        await self.runtime.send_session_end(self.telegram_chat_id)

    def _persist_prediction(
        self, period: str, prediction_type: str, bet_size: str, confidence: float, is_win: bool
    ) -> None:
        with SessionLocal() as db:
            pred = Prediction(
                channel_id=self.channel_id,
                period=period,
                prediction_type=prediction_type,
                bet_size=bet_size,
                confidence=confidence,
                result="WIN" if is_win else "LOSS",
            )
            db.add(pred)
            day = date.today().isoformat()
            row = db.scalar(
                select(ChannelAnalytics).where(
                    ChannelAnalytics.channel_id == self.channel_id, ChannelAnalytics.date_key == day
                )
            )
            if not row:
                row = ChannelAnalytics(channel_id=self.channel_id, date_key=day, wins=0, losses=0, accuracy=0)
                db.add(row)
            if is_win:
                row.wins += 1
            else:
                row.losses += 1
            total = max(1, row.wins + row.losses)
            row.accuracy = round((row.wins / total) * 100, 1)
            db.commit()
