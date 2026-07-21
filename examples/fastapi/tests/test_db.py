from sqlmodel import Session, select

from app.config import TEST_DATABASE_URL
from app.db import get_engine, init_db
from app.models import Item


def test_init_db_creates_item_table():
    engine = get_engine(TEST_DATABASE_URL)
    init_db(engine)
    with Session(engine) as session:
        item = Item(title="hello", description="world")
        session.add(item)
        session.commit()
        session.refresh(item)
        assert item.id is not None
        rows = session.exec(select(Item)).all()
        assert len(rows) >= 1
        session.delete(item)
        session.commit()
