import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Session, User

password_hash = PasswordHash.recommended()
SESSION_DAYS = 14


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


async def create_user(session: AsyncSession, email: str, password: str, display_name: str) -> User:
    existing = await session.scalar(select(User).where(User.email == email.lower()))
    if existing:
        raise ValueError("An account with this email already exists.")
    user = User(email=email.lower(), password_hash=password_hash.hash(password), display_name=display_name.strip())
    session.add(user)
    await session.flush()
    return user


async def authenticate(session: AsyncSession, email: str, password: str) -> User | None:
    user = await session.scalar(select(User).where(User.email == email.lower()))
    if user is None or not password_hash.verify(password, user.password_hash):
        return None
    return user


async def issue_session(session: AsyncSession, user: User) -> str:
    raw_token = secrets.token_urlsafe(32)
    session.add(Session(user_id=user.id, token_hash=hash_session_token(raw_token), expires_at=datetime.now(timezone.utc) + timedelta(days=SESSION_DAYS)))
    await session.commit()
    return raw_token
