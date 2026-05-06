import random
from datetime import datetime

MESSAGES = [
    "🔥 27 USERS WON THIS ROUND",
    "🏆 BIG ENTRY SUCCESS",
    "⚡ VIP USERS BOOKED PROFIT",
    "🚀 3X METHOD ACTIVE",
    "💎 PREMIUM MEMBERS LOCKED PROFIT",
]


def random_engagement_message() -> str:
    base = random.choice(MESSAGES)
    return f"{base}\n🕒 {datetime.now().strftime('%I:%M %p')}"
