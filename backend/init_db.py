
from app.database import engine, Base
from app import models


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Sembilan tabel LITTLEBITES berhasil dibuat!")


if __name__ == "__main__":
    create_tables()
