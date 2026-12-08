from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models import User, Watchlist, WatchlistItem
from app.schemas.watchlists import WatchlistCreate, WatchlistItemCreate, WatchlistItemResponse, WatchlistResponse
from app.services.dependencies import current_user

router = APIRouter(prefix="/api/v1/watchlists", tags=["watchlists"])


def serialize(watchlist: Watchlist, items: list[WatchlistItem]) -> WatchlistResponse:
    return WatchlistResponse(id=watchlist.id, name=watchlist.name, description=watchlist.description, items=[WatchlistItemResponse(id=item.id, item_type=item.item_type, item_value=item.item_value, label=item.label) for item in items])


@router.get("", response_model=list[WatchlistResponse])
async def list_watchlists(user: User = Depends(current_user), session: AsyncSession = Depends(get_session)) -> list[WatchlistResponse]:
    rows = (await session.scalars(select(Watchlist).where(Watchlist.user_id == user.id).order_by(Watchlist.created_at.desc()))).all()
    output: list[WatchlistResponse] = []
    for row in rows:
        items = (await session.scalars(select(WatchlistItem).where(WatchlistItem.watchlist_id == row.id))).all()
        output.append(serialize(row, list(items)))
    return output


@router.post("", response_model=WatchlistResponse, status_code=status.HTTP_201_CREATED)
async def create_watchlist(payload: WatchlistCreate, user: User = Depends(current_user), session: AsyncSession = Depends(get_session)) -> WatchlistResponse:
    row = Watchlist(user_id=user.id, name=payload.name, description=payload.description)
    session.add(row); await session.commit(); await session.refresh(row)
    return serialize(row, [])


@router.post("/{watchlist_id}/items", response_model=WatchlistItemResponse, status_code=status.HTTP_201_CREATED)
async def add_item(watchlist_id: UUID, payload: WatchlistItemCreate, user: User = Depends(current_user), session: AsyncSession = Depends(get_session)) -> WatchlistItemResponse:
    row = await session.scalar(select(Watchlist).where(Watchlist.id == watchlist_id, Watchlist.user_id == user.id))
    if row is None: raise HTTPException(status_code=404, detail="Watchlist not found.")
    item = WatchlistItem(watchlist_id=row.id, item_type=payload.item_type, item_value=payload.item_value, label=payload.label)
    session.add(item); await session.commit(); await session.refresh(item)
    return WatchlistItemResponse(id=item.id, item_type=item.item_type, item_value=item.item_value, label=item.label)
