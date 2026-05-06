from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.database.session import get_db
from app.models.entities import Channel, ChannelAnalytics, Prediction
from app.schemas.common import PredictionOverride

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("/force")
def force_prediction(payload: PredictionOverride, db: Session = Depends(get_db), _=Depends(get_current_admin)):
    channel = db.scalar(select(Channel).where(Channel.id == payload.channel_id))
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    pred = Prediction(
        channel_id=payload.channel_id,
        period=date.today().strftime("%Y%m%d") + "MANUAL",
        prediction_type=payload.prediction_type,
        bet_size=payload.bet_size,
        confidence=88.0,
        result="WIN",
    )
    db.add(pred)
    db.commit()
    db.refresh(pred)
    return pred


@router.get("/analytics")
def prediction_analytics(db: Session = Depends(get_db), _=Depends(get_current_admin)):
    rows = db.scalars(select(ChannelAnalytics)).all()
    return rows
