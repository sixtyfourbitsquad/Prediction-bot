from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ChannelCreate(BaseModel):
    bot_id: int
    title: str
    telegram_chat_id: str
    timezone: str = "Asia/Kolkata"


class ChannelUpdate(BaseModel):
    title: str | None = None
    telegram_chat_id: str | None = None
    timezone: str | None = None
    is_active: bool | None = None
    bot_id: int | None = None


class ChannelSessionCreate(BaseModel):
    channel_id: int
    start_time: str = Field(pattern=r"^\d{2}:\d{2}$")
    end_time: str = Field(pattern=r"^\d{2}:\d{2}$")
    session_duration_minutes: int = Field(ge=5, le=120, default=15)


class ChannelSettingUpsert(BaseModel):
    channel_id: int
    key: str
    value: str


class PredictionOverride(BaseModel):
    channel_id: int
    prediction_type: str = Field(pattern="^(RED|GREEN|VIOLET)$")
    bet_size: str = Field(pattern="^(BIG|SMALL)$")
