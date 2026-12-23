"""
Database configuration and SQLAlchemy models for WindControlBot.
Handles persistent storage for the economy system and user data.
"""

from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# Initialize SQLite database file
DATABASE_URL = "sqlite:///windcontrolbot.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    """Core user profile containing economy balances and basic stats."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    discord_id = Column(String, unique=True, index=True, nullable=False)
    wallet = Column(Integer, default=0)
    bank = Column(Integer, default=0)
    is_blacklisted = Column(Boolean, default=False)
    
    # Relationships
    cards = relationship("UserCard", back_populates="owner", cascade="all, delete-orphan")
    blueprints = relationship("Blueprint", back_populates="designer", cascade="all, delete-orphan")

class UserCard(Base):
    """Tracks collectible cards, items, or premium shop purchases."""
    __tablename__ = 'user_cards'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    card_name = Column(String, nullable=False)
    rarity = Column(String, default="Common")
    
    owner = relationship("User", back_populates="cards")

class Blueprint(Base):
    """Tracks custom engineering designs, vehicles, and weapon systems."""
    __tablename__ = 'blueprints'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    designation = Column(String, nullable=False)  # e.g., "KXF-A Stinger", "S-120"
    category = Column(String, nullable=False)     # e.g., "Aircraft", "Armored Vehicle", "Munition"
    specifications = Column(String, nullable=True) # JSON string of specs
    
    designer = relationship("User", back_populates="blueprints")

def init_db():
    """Creates all tables in the database if they don't already exist."""
    Base.metadata.create_all(bind=engine)