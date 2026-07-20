from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db import get_session
from app.models import Item
from app.schemas import ItemCreate, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])


@router.post("/", response_model=Item)
def create_item(payload: ItemCreate, session: Session = Depends(get_session)) -> Item:
    item = Item.model_validate(payload)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.get("/", response_model=list[Item])
def list_items(session: Session = Depends(get_session)) -> list[Item]:
    return list(session.exec(select(Item)).all())


@router.get("/{item_id}", response_model=Item)
def get_item(item_id: int, session: Session = Depends(get_session)) -> Item:
    item = session.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.patch("/{item_id}", response_model=Item)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    session: Session = Depends(get_session),
) -> Item:
    item = session.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    item.sqlmodel_update(payload.model_dump(exclude_unset=True))
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/{item_id}", response_model=Item)
def delete_item(item_id: int, session: Session = Depends(get_session)) -> Item:
    item = session.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
    return item
