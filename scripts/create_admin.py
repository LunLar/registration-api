from getpass import getpass

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User
from app.security import hash_password


def main():
    name = input("Navn: ")
    email = input("E-post: ")
    country = input("Landkode, for eksempel NO: ").upper()
    password = getpass("Passord: ")

    db = SessionLocal()

    try:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("En bruker med denne e-postadressen finnes allerede.")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            country=country,
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Administrator opprettet.")

    finally:
        db.close()


if __name__ == "__main__":
    main()