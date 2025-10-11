import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from .models.base import Base

# Load environment variables
load_dotenv()

# Use DATABASE_URL if provided, fallback to individual vars
database_url = os.getenv("DATABASE_URL")
if not database_url:
    POSTGRES_USER = os.getenv("POSTGRES_USER", "erp_user")
    POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
    POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
    POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
    POSTGRES_DB = os.getenv("POSTGRES_DB", "erpdb")
    database_url = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

engine = create_engine(database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Use MONGO_URL if provided, fallback to individual vars
MONGO_DB = os.getenv("MONGO_DB", "erpdb")
mongo_url = os.getenv("MONGO_URL", f"mongodb://mongo:{27017}/{MONGO_DB}")
mongo_client = MongoClient(mongo_url)
mongo_db = mongo_client[MONGO_DB]

async_mongo_client = AsyncIOMotorClient(mongo_url)
async_mongo_db = async_mongo_client[MONGO_DB]

# Collections
conversation_sessions = mongo_db.conversation_sessions
agent_audit_trail = mongo_db.agent_audit_trail

# Async Collections
async_conversation_sessions = async_mongo_db.conversation_sessions
async_agent_audit_trail = async_mongo_db.agent_audit_trail

def get_db():
    """Dependency to get PostgreSQL database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all tables in PostgreSQL"""
    Base.metadata.create_all(bind=engine)

def get_mongo_db():
    """Get MongoDB database instance"""
    return mongo_db

def get_async_mongo_db():
    """Get async MongoDB database instance"""
    return async_mongo_db

# Test connections
def test_connections():
    """Test both database connections"""
    try:
        # Test PostgreSQL
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("✅ PostgreSQL connection successful")
        
        # Test MongoDB
        mongo_client.admin.command('ping')
        print("✅ MongoDB connection successful")
        
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False
