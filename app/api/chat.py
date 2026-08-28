from fastapi import APIRouter, Request

from app.schemas.chat import ChatRequest, CreateConversationRequest
from app.core.auth import get_current_user
from app.services.model_service import generate_response
from app.database.crud import (
    create_conversation,
    get_conversation_by_user,
    add_message,
    get_messages_by_conversation,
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

    add_message(data.conversation_id, 'user', data.message)
    response  = generate_response(data.message)
    add_message(data.conversation_id, 'assistant', response)
    return {'response': response}

@router.delete('/conversations/{conversation_id}')
def remove_conversation(conversation_id: int, request: Request):
    user = get_current_user(request)
    if not user:
        return {'error': 'Not authenticated'}

    delete_conversation(conversation_id)
    return {'message': 'Conversation deleted'}