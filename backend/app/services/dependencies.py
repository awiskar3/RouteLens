from datetime import datetime, timezone

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models import Session, User
from app.services.auth import hash_session_token


async def current_user(routelens_session: str | None = Cookie(default=None), session: AsyncSession = Depends(get_session)) -> User:
    if not routelens_session:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    record = await session.scalar(select(Session).where(Session.token_hash == hash_session_token(routelens_session), Session.expires_at > datetime.now(timezone.utc)))
    if record is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired.")
    user = await session.get(User, record.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")
    return user


async def optional_user(routelens_session: str | None = Cookie(default=None), session: AsyncSession = Depends(get_session)) -> User | None:
    if not routelens_session:
        return None
    record = await session.scalar(select(Session).where(Session.token_hash == hash_session_token(routelens_session), Session.expires_at > datetime.now(timezone.utc)))
    return await session.get(User, record.user_id) if record else None
