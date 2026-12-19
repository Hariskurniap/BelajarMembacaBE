from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import security
from .database import get_db
from .models import Child, LoginSession


def owned_child(
    child_id: int,
    session: LoginSession = Depends(security.current_session),
    db: Session = Depends(get_db),
) -> Child:
    child = db.scalar(select(Child).where(Child.id == child_id, Child.user_id == session.user_id))
    if not child:
        raise HTTPException(404, "Data anak tidak ditemukan.")
    return child
