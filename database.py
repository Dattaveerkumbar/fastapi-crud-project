from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Your password @ is encoded as %40
DATABASE_URL = "postgresql://postgres:Veer%40303@localhost/fastapi_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()