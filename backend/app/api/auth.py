from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.config import Settings, get_settings
from app.schemas.auth import LoginRequest, RegisterRequest, UserResponse
from app.services.auth import authenticate, create_user, hash_session_token, issue_session
from app.services.dependencies import current_user
from app.models import Session
from sqlalchemy import delete

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, response: Response, session: AsyncSession = Depends(get_session), settings: Settings = Depends(get_settings)) -> UserResponse:
    try:
        user = await create_user(session, payload.email, payload.password, payload.display_name)
        token = await issue_session(session, user)
    except ValueError as exc:
        await session.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    response.set_cookie("routelens_session", token, httponly=True, samesite="lax", secure=settings.app_env == "production", max_age=14 * 86400)
    return UserResponse.model_validate(user)


@router.post("/login", response_model=UserResponse)
async def login(payload: LoginRequest, response: Response, session: AsyncSession = Depends(get_session), settings: Settings = Depends(get_settings)) -> UserResponse:
    user = await authenticate(session, payload.email, payload.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = await issue_session(session, user)
    response.set_cookie("routelens_session", token, httponly=True, samesite="lax", secure=settings.app_env == "production", max_age=14 * 86400)
    return UserResponse.model_validate(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, routelens_session: str | None = Cookie(default=None), session: AsyncSession = Depends(get_session)) -> None:
    if routelens_session:
        await session.execute(delete(Session).where(Session.token_hash == hash_session_token(routelens_session)))
        await session.commit()
    response.delete_cookie("routelens_session")


@router.get("/me", response_model=UserResponse)
async def me(user=Depends(current_user)) -> UserResponse:
    return UserResponse.model_validate(user)
