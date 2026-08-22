from fastapi import Request
from fastapi.responses import RedirectResponse


def get_current_user(request: Request):
    user_id = request.session.get("user_id")

    if not user_id:
        return None

    return {
        "id": user_id,
        "username": request.session.get("username")
    }


def require_user(request: Request):
    user = get_current_user(request)

    if not user:
        return RedirectResponse(
            url="/",
            status_code=303
        )

    return user