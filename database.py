import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables from ".env"
load_dotenv()

SQLALCHEMY_DATABASE_URL = os.environ["SQLALCHEMY_DATABASE_URL"]

# Create a SQLAlchemy Engine, essentially the database manager which handles connections and executing SQL
# pool_pre_ping=True: Keeps database connection alive if idle for a set amount of time
engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True)
# sessionmaker: Produces session objects, allowing for interaction with the database
# autocommit=False: Prevent accidental commits
# autoflush=False: Flushing means pending changes in session exist in the current transaction, other database sessions cannot see changes
# bind=engine: Session tied to engine previously created
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# Creates base class for ORM models, so tables can be automatically created using the Base class later
Base = declarative_base()

# Dependency for DB session in FastAPI endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()        