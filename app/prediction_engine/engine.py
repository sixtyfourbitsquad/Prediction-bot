import random
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Signal:
    period: str
    prediction_type: str
    bet_size: str
    confidence: float
    next_signal_time: datetime
    next_interval_seconds: int


@dataclass
class PredictionConfig:
    red_weight: int = 45
    green_weight: int = 45
    violet_weight: int = 10
    min_interval_seconds: int = 45
    max_interval_seconds: int = 75
    min_confidence: float = 72.0
    max_confidence: float = 91.0
    rare_high_chance: float = 0.10
    win_rate: float = 0.84


class PredictionEngine:
    def __init__(self, config: PredictionConfig | None = None) -> None:
        self.config = config or PredictionConfig()
        self.history: deque[str] = deque(maxlen=12)
        self.conf_history: deque[float] = deque(maxlen=12)
        self.win_streak = 0
        self.loss_streak = 0
        self.base_weights = {
            "RED": self.config.red_weight,
            "GREEN": self.config.green_weight,
            "VIOLET": self.config.violet_weight,
        }

    def _pick_prediction(self) -> str:
        keys = list(self.base_weights.keys())
        values = list(self.base_weights.values())
        for _ in range(8):
            candidate = random.choices(keys, weights=values, k=1)[0]
            if len(self.history) >= 4 and all(x == candidate for x in list(self.history)[-4:]):
                continue
            if len(self.history) >= 2 and self.history[-2:] == deque(["RED", "GREEN"], maxlen=2) and candidate == "RED":
                continue
            return candidate
        return random.choice(["RED", "GREEN"])

    def _confidence(self, prediction_type: str) -> float:
        low, high = self.config.min_confidence, self.config.max_confidence
        if random.random() < self.config.rare_high_chance:
            low, high = 92.0, 98.0
        if prediction_type == "VIOLET":
            high = min(high, 86.0)
        bias = (self.win_streak * 0.9) - (self.loss_streak * 1.2)
        value = max(65.0, min(98.0, random.uniform(low, high) + bias))
        while value in self.conf_history:
            value = round(value + random.uniform(-1.2, 1.8), 1)
        return round(value, 1)

    def build_signal(self) -> Signal:
        prediction = self._pick_prediction()
        self.history.append(prediction)
        confidence = self._confidence(prediction)
        self.conf_history.append(confidence)
        now = datetime.now()
        next_in_sec = random.randint(self.config.min_interval_seconds, self.config.max_interval_seconds)
        return Signal(
            period=now.strftime("%Y%m%d%H%M"),
            prediction_type=prediction,
            bet_size=random.choice(["BIG", "SMALL"]),
            confidence=confidence,
            next_signal_time=now + timedelta(seconds=next_in_sec),
            next_interval_seconds=next_in_sec,
        )

    def register_result(self, win: bool) -> None:
        if win:
            self.win_streak += 1
            self.loss_streak = 0
        else:
            self.loss_streak += 1
            self.win_streak = 0
