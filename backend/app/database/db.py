import os
import re
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/carhub_ai",
)

# Convert Supabase direct connection to pooler (required for IPv4 providers like Render)
match = re.match(
    r"postgresql(?:\+psycopg2)?://postgres:(.+)@db\.(\w+)\.supabase\.co:5432/postgres",
    DATABASE_URL,
)
if match:
    password, project_ref = match.group(1), match.group(2)
    DATABASE_URL = f"postgresql://postgres.{project_ref}:{password}@aws-0-eu-central-1.pooler.supabase.com:5432/postgres"

DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

if "?" not in DATABASE_URL:
    DATABASE_URL += "?sslmode=require"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
