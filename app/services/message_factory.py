import random
from app.prediction_engine.engine import Signal

HEADERS = [
    "YAARWIN AI SIGNAL",
    "QUANTUM FLOW SIGNAL",
    "NEURAL MARKET SCAN",
]
PHRASES = [
    "AI FLOW DETECTED",
    "MOMENTUM WINDOW OPEN",
    "PATTERN LOCKED IN",
]
HEAT = ["LOW", "MEDIUM", "HIGH", "EXTREME"]
EMOJIS = ["⚡", "🔥", "🎯", "💎", "🚀"]


def build_signal_message(signal: Signal, template_bodies: list[str] | None = None) -> str:
    if template_bodies:
        tmpl = random.choice(template_bodies)
        return (
            tmpl.replace("{period}", signal.period)
            .replace("{prediction}", signal.prediction_type)
            .replace("{bet}", signal.bet_size)
            .replace("{confidence}", str(signal.confidence))
            .replace("{next_signal}", signal.next_signal_time.strftime("%I:%M:%S %p"))
        )
    icon = random.choice(EMOJIS)
    return (
        "━━━━━━━━━━━━━━\n"
        f"{icon} <b>{random.choice(HEADERS)}</b>\n"
        "━━━━━━━━━━━━━━\n\n"
        "🎰 <b>WINGO 1 MINUTE</b>\n\n"
        f"⚡ <b>PERIOD:</b> {signal.period}\n"
        f"🎨 <b>PREDICTION:</b> {signal.prediction_type}\n"
        f"💸 <b>BET:</b> {signal.bet_size}\n"
        f"📊 <b>CONFIDENCE:</b> {signal.confidence}%\n"
        f"🔥 <b>MARKET HEAT:</b> {random.choice(HEAT)}\n"
        f"⏰ <b>NEXT SIGNAL:</b> {signal.next_signal_time.strftime('%I:%M:%S %p')}\n\n"
        f"{icon} <i>{random.choice(PHRASES)}</i>\n"
        "━━━━━━━━━━━━━━"
    )
