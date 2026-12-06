from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import (
    get_admin_user,
    get_current_user,
)
from app.models import User
from app.schemas import (
    SegmentResponse,
    UserCreate,
    UserResponse,
    UserUpdate,
)
from app.security import hash_password


router = APIRouter()


def user_to_response(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "country": user.country,
        "role": user.role,
        "created_at": user.created_at,
    }


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = db.scalar(
        select(User).where(
            User.email == user_data.email
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="E-postadressen er allerede registrert"
        )

    user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(
            user_data.password
        ),
        country=user_data.country.upper(),
        role="user"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


@router.get(
    "",
    response_model=list[UserResponse]
)
def get_users(
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user)
):
    return db.scalars(
        select(User)
    ).all()


@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if (
        current_user.id != user_id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Du har ikke tilgang til denne brukeren"
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brukeren finnes ikke"
        )

    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse
)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if (
        current_user.id != user_id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Du kan ikke endre denne brukeren"
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brukeren finnes ikke"
        )

    if user_data.name is not None:
        user.name = user_data.name

    if user_data.country is not None:
        user.country = user_data.country.upper()

    db.commit()
    db.refresh(user)

    return user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user)
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brukeren finnes ikke"
        )

    db.delete(user)
    db.commit()


@router.get(
    "/{user_id}/segment",
    response_model=SegmentResponse
)
def get_user_segment(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if (
        current_user.id != user_id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Du har ikke tilgang"
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brukeren finnes ikke"
        )

    activity_count = len(user.activities)

    if user.role == "admin":
        segment = "administrator"
        reason = "Brukeren har administratorrolle"
    elif activity_count >= 20:
        segment = "high-activity"
        reason = "Minst 20 registrerte aktiviteter"
    elif activity_count >= 5:
        segment = "medium-activity"
        reason = "Mellom 5 og 19 registrerte aktiviteter"
    else:
        segment = "low-activity"
        reason = "Mindre enn 5 registrerte aktiviteter"

    return {
        "user_id": user.id,
        "segment": segment,
        "reason": reason,
        "links": {
            "self": f"/api/users/{user.id}/segment",
            "user": f"/api/users/{user.id}",
            "activities": f"/api/users/{user.id}/activities"
        }
    }