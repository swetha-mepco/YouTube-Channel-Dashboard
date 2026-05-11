from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from urllib.parse import quote_plus

# URL encode the password to handle special characters
password = "SWETHA*1s"
encoded_password = quote_plus(password)

DATABASE_URL = f"mysql+pymysql://root:{encoded_password}@localhost:3306/youtube_db"

engine = create_engine(
    DATABASE_URL, pool_size=20, max_overflow=30, pool_pre_ping=True, pool_recycle=3600
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_session():
    return SessionLocal()
