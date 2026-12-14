from app.database import engine, Base, SessionLocal
from app.models import FoodItem
from app.search_engine import CATEGORY_MAPPING, food_search_engine


def sync_catalog(db):
    """Tambahkan komoditas workbook yang belum ada tanpa mengganti ID atau data lokal."""
    existing = {name.strip().casefold() for name, in db.query(FoodItem.name)}
    missing = [name for name in food_search_engine.foods if name.casefold() not in existing]
    for name in missing:
        db.add(FoodItem(name=name, food_group=CATEGORY_MAPPING.get(name)))
    return len(missing)


def create_tables():
    Base.metadata.create_all(bind=engine)
    with SessionLocal.begin() as db:
        count = sync_catalog(db)
    print(f"Tabel siap. {count} komoditas Bapanas ditambahkan.")


if __name__ == "__main__":
    create_tables()
