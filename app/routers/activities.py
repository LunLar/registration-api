from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Activity, User
from app.schemas import ActivityResponse


router = APIRouter()


@router.get(
    "",
    response_model=list[ActivityResponse]
)
def get_activities(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(Activity).order_by(
        desc(Activity.created_at)
    )

    if current_user.role != "admin":
        query = query.where(
            Activity.user_id == current_user.id
        )

    return db.scalars(query).all()


@router.get(
    "/user/{user_id}",
    response_model=list[ActivityResponse]
)
def get_user_activities(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if (
        current_user.id != user_id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="Du har ikke tilgang"
        )

    return db.scalars(
        select(Activity)
        .where(Activity.user_id == user_id)
        .order_by(desc(Activity.created_at))
    ).all()