from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password
from app.models.entities import Admin


def login(db: Session, username: str, password: str) -> str:
    admin = db.scalar(select(Admin).where(Admin.username == username, Admin.is_active.is_(True)))
    if not admin or not verify_password(password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return create_access_token(str(admin.id))
