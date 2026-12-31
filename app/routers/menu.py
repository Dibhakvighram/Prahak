from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MenuItem
from app.schemas import MenuItemOut

router = APIRouter(prefix="/api/menu", tags=["Menu"])


@router.get("", response_model=list[MenuItemOut])
def list_menu_items(
    category: Optional[str] = Query(default=None, description="Godavari Specials or Hak Specials"),
    dietary_tag: Optional[str] = Query(default=None, description="Veg, Non-Veg, Vegan, or Spicy"),
    db: Session = Depends(get_db),
):
    query = db.query(MenuItem).filter(MenuItem.is_available.is_(True))
    if category and category.lower() != "all":
        query = query.filter(MenuItem.category.ilike(category.strip()))
    if dietary_tag and dietary_tag.lower() != "all":
        query = query.filter(MenuItem.dietary_tag.ilike(f"%{dietary_tag.strip()}%"))
    return query.order_by(MenuItem.category.asc(), MenuItem.name.asc()).all()
