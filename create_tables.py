# create_tables.py

from database.db import engine  # Correct import from database.py
from database.models import Base

# This will create all tables defined in the models.py file
Base.metadata.create_all(bind=engine)

print("Tables created successfully!")
