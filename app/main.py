import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from app.api.auth import router as auth_router
from app.api.chat import router as chat_router
from app.core.config import SESSION_SECRET
from app.core.auth import require_user

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET
)

app.include_router(auth_router)
app.include_router(chat_router)

app.mount(
    '/static',
    StaticFiles(directory='app/static'),
    name='static'
)
templates = Jinja2Templates(directory='app/templates')

@app.get('/')
def login_page(request: Request):
    if request.session.get('user_id'):
        return RedirectResponse(url='/chat', status_code=303)
    
    return templates.TemplateResponse(
        request=request,
        name='login.html'
    )

@app.get('/signup')
def signup(request: Request):
    if request.session.get('user_id'):
            return RedirectResponse(url='/chat', status_code=303)
        
    return templates.TemplateResponse(
        request=request,
        name='signup.html'
    )

@app.get('/chat')
def chat_page(request: Request):
    user = require_user(request)

    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        request=request,
        name='chat.html',
        context={
            'user': user
        }
    )