from dataclasses import dataclass
from datetime import datetime

@dataclass
class User:
    id: int
    username: str
    email: str
    password_hash: str
    created_at: datetime

@dataclass
class Conversation:
    id: int
    user_id: int
    title: str
    created_at: datetime
    updated_at: datetime

@dataclass
class Message:
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: str