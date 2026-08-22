from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.core.security import hash_password, verify_password
from app.database.crud import create_user, get_user_by_email
from app.schemas.auth import SignupRequest, LoginRequest

router = APIRouter(
    prefix='/api/auth',
    tags=['Authentication']
)

@router.post('/signup')
def signup(data: SignupRequest):
    existing_user = get_user_by_email(data.email)

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail='Email is already registered'
        )

    password_hash = hash_password(data.password)

    user = create_user(
        username=data.username,
        email=data.email,
        password_hash=password_hash
    )

    return {
        'message': 'Account created successfully',
        'user': {
            'id': user[0],
            'username': user[1],
            'email': user[2],
        }
    }

@router.post('/login')
def login(data: LoginRequest, request: Request):
    user = get_user_by_email(data.email)

    if not user:
        raise HTTPException(
            status_code=401,
            detail='Invalid email or password'
        )
    password_hash = user[3]

    if not verify_password(data.password, password_hash):
        raise HTTPException(
            status_code=401,
            detail='Invalid email or password'
        )

    request.session['user_id'] = user[0]
    request.session['username'] = user[1]

    return {
        'message': 'Login successful',
        'user': {
            'id': user[0],
            'username': user[1],
        }
    }

@router.post('/logout')
def logout(request: Request):
    request.session.clear()

    return {
        'message': 'Logged out successfully'
    }