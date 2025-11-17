
# from sqlmodel import SQLModel, create_engine, Session
# from core.config import settings

# DATABASE_URL = "mysql+pymysql://root:kite@localhost:3306/laundry_db"


# print(f"\n Connecting to Database: {DATABASE_URL}")  # full connection string shown

# engine = create_engine(DATABASE_URL, echo=True)

# def create_db_and_tables():
#     SQLModel.metadata.create_all(engine)

# def get_db():
#     with Session(engine) as session:
#         yield session
# #

# db/session.py
# db/session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from core.config import settings

# MySQL connection
DATABASE_URL = "mysql+pymysql://laundry_user:laundry_password@localhost:3306/laundry_db"

engine = create_engine(DATABASE_URL, echo=True)

# SQLAlchemy session (NOT SQLModel Session)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_db_and_tables():
    print("🔄 Creating database tables...")
    SQLModel.metadata.create_all(engine)
    print("✅ Tables created successfully!")