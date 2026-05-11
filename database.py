# database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Define the database URL (update this with your credentials)
DATABASE_URL = "mysql+pymysql://root:SWETHA*1s@localhost:3306/youtube_db"

# Create an engine instance
engine = create_engine(DATABASE_URL, pool_size=10, max_overflow=20)

# SessionLocal to create session objects for interacting with the database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# The following import will be used in your models.py
# This line will not raise errors as you import from the current script
