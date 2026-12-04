from fastapi import APIRouter, Request, HTTPException
from groq import APIConnectionError, APIStatusError, RateLimitError

from app.schemas.chat import ChatRequest, CreateConversationRequest
from app.core.auth import get_current_user
from app.services.model_service import generate_response
from app.database.crud import (
    create_conversation,
    get_conversation_by_user,
    add_message,
    get_messages_by_conversation,
    get_recent_messages,
    delete_conversation
)

router = APIRouter(
    prefix='/api/chat',
    tags=['Chat']
)

@router.post('/conversations')
def new_conversation(data: CreateConversationRequest, request: Request):
    user = get_current_user(request)
    if not user:
        return {'error': 'Not authenticated'}

    conversation = create_conversation(user['id'], data.title)
    return {
        'id': conversation[0],
        'title': conversation[2],
        'created_at': str(conversation[3])
    }

@router.get('/conversations')
def list_conversations(request: Request):
    user = get_current_user(request)
    if not user:
        return {'error': 'Not authenticated'}

    conversations = get_conversation_by_user(user['id'])
    return [
        {
            'id': c[0],
            'title': c[2],
            'updated_at': str(c[4])
        }
        for c in conversations
    ]

@router.get('/conversations/{conversation_id}/messages')
def get_messages(conversation_id: int, request: Request):
    user = get_current_user(request)
    if not user:
        return {'error': 'Not authenticated'}

    messages = get_messages_by_conversation(conversation_id)
    return [
        {
            'role': m[2],
            'content': m[3]
        }
        for m in messages
    ]

@router.post('')
def chat(data: ChatRequest, request: Request):
    user = get_current_user(request)

    if not user:
        return {
            'error': 'Not authenticated'
        }

    history = [
        {'role': message[2], 'content': message[3]}
        for message in get_recent_messages(data.conversation_id)
    ]
    add_message(data.conversation_id, 'user', data.message)
    try:
        response = generate_response(data.message, history=history)
    except RateLimitError:
        raise HTTPException(
            status_code=429,
            detail="AI usage limit reached. Please try again later.",
        )
    except (APIConnectionError, APIStatusError):
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable.",
        )
    add_message(data.conversation_id, 'assistant', response)
    return {'response': response}

@router.delete('/conversations/{conversation_id}')
def remove_conversation(conversation_id: int, request: Request):
    user = get_current_user(request)
    if not user:
        return {'error': 'Not authenticated'}

    delete_conversation(conversation_id)
    return {'message': 'Conversation deleted'}
