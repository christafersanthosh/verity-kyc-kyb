
from getpass import getpass

from app.database import Base, engine, SessionLocal
from app.models import Admin
from app.security import hash_password


def create_admin():
    # Ensure database tables exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        print("\n--- CREATE ADMIN ACCOUNT ---")

        email = input("Enter admin email: ").strip().lower()

        existing_admin = (
            db.query(Admin)
            .filter(Admin.email == email)
            .first()
        )

        if existing_admin:
            print("An admin account with this email already exists.")
            return

        password = getpass("Enter admin password: ")
        confirm_password = getpass("Confirm admin password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        admin = Admin(
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print("\nAdmin account created successfully!")
        print("Admin ID:", admin.id)
        print("Admin email:", admin.email)
        print("Admin role:", admin.role)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
