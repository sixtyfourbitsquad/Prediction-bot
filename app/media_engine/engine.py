import random
from collections import defaultdict, deque


class MediaEngine:
    def __init__(self) -> None:
        self.media_by_category: dict[str, list[str]] = defaultdict(list)
        self.recent: dict[str, deque[str]] = defaultdict(lambda: deque(maxlen=3))

    def load_defaults(self) -> None:
        self.media_by_category.update(
            {
                "SESSION": ["CAACAgUAAxkBAAEB1xpl-session1", "CAACAgUAAxkBAAEB1xpl-session2"],
                "PRE_SIGNAL": ["CAACAgUAAxkBAAEB1xpl-pre1"],
                "WIN": ["CAACAgUAAxkBAAEB1xpl-win1"],
                "LOSS": ["CAACAgUAAxkBAAEB1xpl-loss1"],
                "METHOD": ["CAACAgUAAxkBAAEB1xpl-method1"],
            }
        )

    def load_channel_pack(self, stickers_by_category: dict[str, list[str]]) -> None:
        for category, items in stickers_by_category.items():
            if items:
                self.media_by_category[category] = items

    def pick(self, category: str) -> str | None:
        choices = self.media_by_category.get(category, [])
        if not choices:
            return None
        candidates = [x for x in choices if x not in self.recent[category]] or choices
        chosen = random.choice(candidates)
        self.recent[category].append(chosen)
        return chosen
