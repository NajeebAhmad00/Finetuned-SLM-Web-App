from fastapi import APIRouter, Request

from app.schemas.chat import ChatRequest
from app.core.auth import get_current_user
from app.services.model_service import generate_response

router = APIRouter(
    prefix='/api/chat',
    tags=['Chat']
)

@router.post("")
def chat(data: ChatRequest, request: Request):
    user = get_current_user(request)

    if not user:
        return {
            'error': 'Not authenticated'
        }

    response = generate_response(data.message)

    return {
        'response': response
    }