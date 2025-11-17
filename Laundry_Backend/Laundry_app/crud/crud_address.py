# from sqlmodel import Session, select
# from typing import List, Optional
# from models.address import Address
# from schemas.address import AddressCreate, AddressUpdate

# class CRUDAddress:
#     def get_by_id(self, db: Session, address_id: int) -> Optional[Address]:
#         return db.get(Address, address_id)
    
#     def get_by_user(self, db: Session, user_id: int) -> List[Address]:
#         statement = select(Address).where(Address.user_id == user_id)
#         return db.exec(statement).all()
    
#     def create(self, db: Session, address_in: AddressCreate, user_id: int) -> Address:
#         db_address = Address(**address_in.dict(), user_id=user_id)
#         db.add(db_address)
#         db.commit()
#         db.refresh(db_address)
#         return db_address
    
#     def update(self, db: Session, address_id: int, address_in: AddressUpdate) -> Optional[Address]:
#         address = self.get_by_id(db, address_id)
#         if address:
#             update_data = address_in.dict(exclude_unset=True)
#             for field, value in update_data.items():
#                 setattr(address, field, value)
#             db.add(address)
#             db.commit()
#             db.refresh(address)
#         return address
    
#     def delete(self, db: Session, address_id: int) -> bool:
#         address = self.get_by_id(db, address_id)
#         if address:
#             db.delete(address)
#             db.commit()
#             return True
#         return False

# crud_address = CRUDAddress()

from sqlmodel import Session, select
from models.address import Address
from typing import List, Optional
# Laundry_app/crud/crud_address.py
from sqlalchemy.orm import Session
from models.address import Address

class CRUDAddress:
    def get_by_id(self, db: Session, address_id: int):
        return db.query(Address).filter(Address.address_id == address_id).first()

    def get_by_user_id(self, db: Session, user_id: int):
        return db.query(Address).filter(Address.user_id == user_id).all()

    def create(self, db: Session, address_data: dict):
        address = Address(**address_data)
        db.add(address)
        db.commit()
        db.refresh(address)
        return address

    def update(self, db: Session, address_id: int, address_data: dict):
        address = self.get_by_id(db, address_id)
        if address:
            for key, value in address_data.items():
                setattr(address, key, value)
            db.add(address)
            db.commit()
            db.refresh(address)
        return address

    def delete(self, db: Session, address_id: int):
        address = self.get_by_id(db, address_id)
        if address:
            db.delete(address)
            db.commit()
            return True
        return False

    def get_default_address(self, db: Session, user_id: int):
        return db.query(Address).filter(
            Address.user_id == user_id,
            Address.is_default == True
        ).first()

crud_address = CRUDAddress()