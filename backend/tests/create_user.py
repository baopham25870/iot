import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
import models
from sqlalchemy.orm import Session
from core.database import SessionLocal
from core.security import hash_password
from models.user import User


def create_user(
    username: str,
    password: str,
    full_name: str | None = None,
):
    db: Session = SessionLocal()
    try:
        user = User(
            username=username,
            password_hash=hash_password(password),
            full_name=full_name,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"Created user: {user.username} (id={user.id})")
    finally:
        db.close()


if __name__ == "__main__":
    create_user(
        username="admin",
        password="123456",
        full_name="Admin User",
    )