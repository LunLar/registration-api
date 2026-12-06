import os
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.database import SessionLocal
from app.models import Activity
from app.security import decode_access_token


class TrackingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next
    ):
        start_time = time.perf_counter()

        response = await call_next(request)

        elapsed_ms = (
            time.perf_counter() - start_time
        ) * 1000

        user_id = None

        authorization = request.headers.get(
            "Authorization"
        )

        if authorization and authorization.startswith(
            "Bearer "
        ):
            token = authorization.removeprefix(
                "Bearer "
            )
            user_id = decode_access_token(token)

        activity = Activity(
            user_id=user_id,
            method=request.method,
            endpoint=request.url.path,
            status_code=response.status_code,
            response_time_ms=round(elapsed_ms, 2),
            server_id=os.getenv(
                "SERVER_ID",
                "local-server"
            ),
            ip_address=(
                request.client.host
                if request.client
                else None
            )
        )

        try:
            db = SessionLocal()
            db.add(activity)
            db.commit()
            db.close()
        except Exception:
            # Logging skal ikke gjøre at API-kallet feiler.
            pass

        response.headers["X-Response-Time-Ms"] = str(
            round(elapsed_ms, 2)
        )

        return response