from app.database import get_db
from app.models import User
from app.security import hash_password

db_generator = get_db()
db = next(db_generator)

try:
    # Cari akun berdasarkan email
    admin = db.query(User).filter(
        User.email == "admin@littlebites.com"
    ).first()

    user = db.query(User).filter(
        User.email == "orangtua@example.com"
    ).first()

    if admin is None:
        print("Akun admin tidak ditemukan!")

    elif user is None:
        print("Akun user tidak ditemukan!")

    else:
        # Atur password dan role admin
        admin.password_hash = hash_password("admin123")
        admin.role = "admin"

        # Atur password dan role user
        user.password_hash = hash_password("user1234")
        user.role = "user"

        db.commit()

        print("Password berhasil diperbarui!")
        print("Admin: admin123")
        print("User: user1234")

except Exception as error:
    db.rollback()
    print("Gagal:", error)

finally:
    db_generator.close()
