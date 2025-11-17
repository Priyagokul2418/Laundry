# Laundry_app/crud/crud_user.py
from sqlmodel import select
from sqlalchemy.orm import Session
from models.user import User

class CRUDUser:
    def get_by_mobile(self, db: Session, mobile_no: str):
        # FIX: Use SQLAlchemy query instead of db.exec()
        return db.query(User).filter(User.mobile_no == mobile_no).first()

    def get_by_email(self, db: Session, email: str):
        return db.query(User).filter(User.email == email).first()

    def get_by_id(self, db: Session, user_id: int):
        return db.query(User).filter(User.user_id == user_id).first()

    def get_by_name(self, db: Session, name: str):
        return db.query(User).filter(User.name == name).first()

    def create(self, db: Session, user_data: dict):
        user = User(**user_data)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update(self, db: Session, user_id: int, user_data: dict):
        user = self.get_by_id(db, user_id)
        if user:
            for key, value in user_data.items():
                setattr(user, key, value)
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    def authenticate_by_mobile(self, db: Session, mobile_no: str, password: str):
        from core.security import verify_password
        user = self.get_by_mobile(db, mobile_no)
        if user and verify_password(password, user.password):
            return user
        return None

    def authenticate_by_name(self, db: Session, name: str, password: str):
        from core.security import verify_password
        user = self.get_by_name(db, name)
        if user and verify_password(password, user.password):
            return user
        return None

crud_user = CRUDUser()