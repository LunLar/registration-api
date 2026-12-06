from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_admin_user
from app.models import Activity, User


router = APIRouter()


@router.get("/usage")
def usage_statistics(
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user)
):
    total_requests = db.scalar(
        select(func.count(Activity.id))
    ) or 0

    average_response_time = db.scalar(
        select(func.avg(Activity.response_time_ms))
    ) or 0

    status_counts = db.execute(
        select(
            Activity.status_code,
            func.count(Activity.id)
        )
        .group_by(Activity.status_code)
    ).all()

    return {
        "total_requests": total_requests,
        "average_response_time_ms": round(
            float(average_response_time),
            2
        ),
        "status_codes": {
            str(status_code): count
            for status_code, count in status_counts
        },
        "_links": {
            "users": "/api/users",
            "activities": "/api/activities"
        }
    }


@router.get("/users-by-country")
def users_by_country(
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user)
):
    rows = db.execute(
        select(
            User.country,
            func.count(User.id)
        )
        .group_by(User.country)
    ).all()

    return {
        "countries": {
            country: count
            for country, count in rows
        }
    }